# Codex Bridge local launcher 1.1.1 (Python standard library)
import argparse, datetime, json, os, pathlib, re, sqlite3, subprocess, sys, threading, time, uuid
VERSION = "1.1.1"
ROOT = pathlib.Path(os.environ["LOCALAPPDATA"]) / "CodexBridge"
SESSIONS = pathlib.Path.home() / ".codex" / "sessions"
COLORS = {"INIT":"36","INFO":"36","RUN":"36","READ":"34","EDIT":"35","EXEC":"34","PASS":"32","DONE":"32","WARN":"33","ERROR":"31","AGENT":"37","USAGE":"90"}
def now(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")
def clean(value, limit=600):
    s = str(value or "")
    s = re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", s).replace("\r","")
    s = s.replace("\n", "\n                 ")
    return s[:limit] + (" … [see raw log]" if len(s)>limit else "")
def enable_color():
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR"): return False
    if os.name == "nt":
        try:
            import ctypes
            h=ctypes.windll.kernel32.GetStdHandle(-11)
            mode=ctypes.c_ulong()
            return bool(ctypes.windll.kernel32.GetConsoleMode(h,ctypes.byref(mode)) and ctypes.windll.kernel32.SetConsoleMode(h,mode.value|4))
        except Exception: return False
    return True
COLOR=enable_color()
def printer(log=None, stream=None):
    stream=stream or sys.stdout
    lock=threading.Lock()
    def emit(tag, msg, stamp=None):
        stamp=(stamp or now())
        try: stamp=datetime.datetime.fromisoformat(stamp.replace("Z","+00:00")).astimezone().isoformat(timespec="seconds")
        except (ValueError,TypeError): stamp=now()
        text=f"{stamp[11:19]} [{tag:<5}] {clean(msg)}"
        with lock:
            if log: log.write(text+"\n"); log.flush()
            if COLOR and stream is sys.stdout: print(f"\x1b[{COLORS.get(tag,'37')}m{text}\x1b[0m",file=stream,flush=True)
            else: print(text,file=stream,flush=True)
    return emit
def get_thread(thread):
    thread=str(uuid.UUID(thread))
    p=pathlib.Path.home()/".codex"/"state_5.sqlite"
    with sqlite3.connect(p.as_uri()+"?mode=ro",uri=True,timeout=3) as c:
        c.execute("PRAGMA query_only=ON")
        r=c.execute("SELECT id,cwd,rollout_path,source FROM threads WHERE id=? AND archived=0",(thread,)).fetchone()
    if not r: raise ValueError("Thread not found or archived")
    return r
def atomic_json(path,data):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    os.replace(tmp,path)
def run(a):
    exe=pathlib.Path(a.codex).resolve(strict=True)
    cwd=pathlib.Path(a.cwd).resolve(strict=True)
    if not cwd.is_dir() or exe.name.lower()!="codex.exe": raise ValueError("Verified codex.exe and existing cwd required")
    if a.thread:
        r=get_thread(a.thread)
        if not os.path.samefile(r[1],cwd): raise ValueError("Thread cwd mismatch")
    approval=a.approval or ("auto-review" if a.sandbox=="workspace-write" else "never")
    if approval=="auto-review" and a.sandbox!="workspace-write": raise ValueError("Auto-review requires workspace-write; read-only remains read-only")
    run_id=uuid.uuid4().hex
    folder=ROOT/"runs"/run_id
    folder.mkdir(parents=True,exist_ok=False)
    state={"run_id":run_id,"thread_id":a.thread,"cwd":str(cwd),"sandbox":a.sandbox,"approval_requested":approval,"mode":a.mode,"status":"starting","started":now(),"launcher_pid":os.getpid(),"usage":None,"returncode":None}
    status=folder/"status.json"
    atomic_json(status,state)
    cmd=[str(exe),"exec"]
    if approval=="auto-review": cmd+=["--approve-for-me"]
    else: cmd+=["--sandbox",a.sandbox,"-c",'approval_policy="never"']
    if a.thread: cmd+=["resume"]
    if a.allow_non_git: cmd+=["--skip-git-repo-check"]
    cmd+=["--json"]
    if a.thread: cmd+=[a.thread]
    cmd+=["--",a.prompt]
    t0=time.monotonic()
    seen=set(); finished=False; failed=False; mismatch=False; messages=[]
    with (folder/"events.jsonl").open("w",encoding="utf-8",newline="\n") as raw,(folder/"stderr.log").open("w",encoding="utf-8") as err,(folder/"pretty.log").open("w",encoding="utf-8") as pretty:
        emit=printer(pretty,sys.stderr if a.mode=="structured" else sys.stdout)
        emit("INIT",f"Codex Bridge {VERSION} | {a.mode} | {a.sandbox} | approval={approval} (requested)")
        emit("INFO",f"RunId: {run_id} | cwd: {cwd}")
        emit("INFO",f"Logs: {folder}")
        try:
            p=subprocess.Popen(cmd,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding="utf-8",errors="replace",bufsize=1,shell=False)
        except OSError as e:
            state.update(status="failed",error=str(e),ended=now()); atomic_json(status,state); emit("ERROR",str(e)); return 1
        state.update(status="running",codex_pid=p.pid); atomic_json(status,state)
        def drain():
            for line in p.stderr:
                err.write(line); err.flush()
                if a.mode=="hybrid": emit("WARN" if "warn" in line.lower() or "deprecated" in line.lower() else "INFO",line.rstrip())
                else: print(line.rstrip(),file=sys.stderr,flush=True)
        reader=threading.Thread(target=drain,daemon=True); reader.start()
        for line in p.stdout:
            raw.write(line); raw.flush()
            if a.mode=="structured": print(line.rstrip(),flush=True)
            try: e=json.loads(line)
            except ValueError:
                if a.mode=="hybrid": emit("WARN","Non-JSON stdout retained in events.jsonl")
                continue
            typ=e.get("type",""); item=e.get("item") or {}; kind=item.get("type","")
            def show(tag,msg):
                if a.mode=="hybrid": emit(tag,msg)
            if typ=="thread.started":
                got=e.get("thread_id"); state["thread_id"]=got; atomic_json(status,state)
                mismatch=bool(a.thread and got!=a.thread)
                show("ERROR" if mismatch else "INIT",f"Thread: {got}" + (" (unexpected UUID)" if mismatch else ""))
            elif typ=="turn.started": show("RUN","Turn started")
            elif typ in ("turn.failed","error"):
                failed=True; show("ERROR",e.get("message") or (e.get("error") or {}).get("message") or typ)
            elif typ=="turn.completed":
                finished=True; state["usage"]=e.get("usage"); atomic_json(status,state)
                show("USAGE",json.dumps(e.get("usage"),ensure_ascii=False))
            elif typ in ("item.started","item.completed"):
                key=(typ,item.get("id"))
                if item.get("id") and key in seen: continue
                seen.add(key)
                if kind=="agent_message" and typ=="item.completed":
                    msg=item.get("text",""); messages.append(msg); show("AGENT",msg)
                elif kind=="command_execution":
                    show("EXEC",f"{'Start' if typ=='item.started' else 'End'} | {item.get('command','')} | exit={item.get('exit_code','-')}")
                elif kind=="file_change":
                    changes=item.get("changes") or []; show("EDIT",", ".join(str(c.get("path","")) for c in changes) or kind)
                elif kind in ("mcp_tool_call","collab_tool_call","web_search","todo_list"):
                    show("RUN",f"{kind} {item.get('server','')} {item.get('tool','')} {item.get('status','')}")
                elif kind=="error":
                    msg=item.get("message",""); show("WARN" if "deprecated" in msg.lower() else "ERROR",msg)
                # Deliberately omit reasoning and tool-output bodies in the display.
        rc=p.wait(); reader.join(timeout=5)
        state.update(status="completed" if rc==0 and finished and not failed and not mismatch and state.get("thread_id") else ("failed" if rc!=0 or failed or mismatch else "unknown"),returncode=rc,ended=now(),elapsed_seconds=round(time.monotonic()-t0,2))
        (folder/"last-message.txt").write_text(messages[-1] if messages else "",encoding="utf-8")
        atomic_json(status,state)
        emit("DONE" if state["status"]=="completed" else "ERROR",f"{state['status']} | exit={rc} | {state['elapsed_seconds']}s | {status}")
        return 0 if state["status"]=="completed" else (rc if rc else 2)
def watch(a):
    thread,cwd,rollout,source=get_thread(a.thread)
    p=pathlib.Path(rollout).resolve(strict=True)
    if p.suffix.lower()!=".jsonl" or not any(os.path.samefile(parent,SESSIONS) for parent in p.parents): raise ValueError("Unsupported rollout location or format")
    emit=printer()
    emit("INIT",f"Read-only watch | {thread} | {source}")
    emit("INFO",cwd)
    count=0; t0=time.monotonic(); heartbeat=t0; observed_start=False
    if a.until_turn_end and not (a.follow and a.from_end): raise ValueError("--until-turn-end requires --follow --from-end")
    with p.open("rb") as f:
        if a.from_end: f.seek(0,2)
        while True:
            pos=f.tell(); line=f.readline()
            if not line or not line.endswith(b"\n"):
                f.seek(pos)
                if not a.follow: break
                if p.stat().st_size < pos: raise RuntimeError("Rollout changed; stop and reattach explicitly")
                if a.timeout_seconds and time.monotonic()-t0>=a.timeout_seconds:
                    emit("WARN","Watch timeout; execution state unknown"); return 2
                if time.monotonic()-heartbeat>=10:
                    emit("INFO","Watching; no new complete event at this instant (not a task-state assertion)"); heartbeat=time.monotonic()
                time.sleep(.3); continue
            try: r=json.loads(line)
            except (ValueError,UnicodeError): emit("WARN","Malformed event skipped"); continue
            k=r.get("type"); v=r.get("payload") or {}; stamp=r.get("timestamp")
            tag=msg=None
            if k=="event_msg" and v.get("type") in ("task_started","task_complete","turn_aborted"):
                event=v["type"]; tag={"task_started":"RUN","task_complete":"DONE","turn_aborted":"WARN"}[event]; msg=event
            elif k=="response_item" and v.get("type")=="message" and v.get("role")=="assistant":
                tag="AGENT"; msg="\n".join(x.get("text","") for x in v.get("content",[]) if isinstance(x,dict))
            elif k=="response_item" and v.get("type") in ("function_call","custom_tool_call"):
                tag="EXEC"; msg=v.get("name","tool call")
            if tag: emit(tag,msg,stamp); count+=1; heartbeat=time.monotonic()
            if tag=="RUN" and msg=="task_started": observed_start=True
            if a.until_turn_end and observed_start and tag in ("DONE","WARN") and msg in ("task_complete","turn_aborted"):
                return 0 if msg=="task_complete" else 2
    emit("INFO",f"Displayed {count} persisted events; no active-state inference")
    return 0
def main():
    if hasattr(sys.stdout,"reconfigure"): sys.stdout.reconfigure(encoding="utf-8",errors="replace")
    p=argparse.ArgumentParser(description="Codex Bridge local launcher")
    p.add_argument("--version",action="version",version=VERSION)
    s=p.add_subparsers(dest="action",required=True)
    r=s.add_parser("run"); r.add_argument("--codex",required=True); r.add_argument("--cwd",required=True); r.add_argument("--thread"); r.add_argument("--sandbox",choices=["read-only","workspace-write"],default="read-only"); r.add_argument("--approval",choices=["auto-review","never"],help="Default: auto-review for workspace-write; never for read-only"); r.add_argument("--mode",choices=["hybrid","structured"],default="hybrid"); r.add_argument("--allow-non-git",action="store_true"); r.add_argument("--prompt",required=True)
    w=s.add_parser("watch"); w.add_argument("--thread",required=True); w.add_argument("--follow",action="store_true"); w.add_argument("--from-end",action="store_true"); w.add_argument("--until-turn-end",action="store_true"); w.add_argument("--timeout-seconds",type=float,default=0)
    a=p.parse_args()
    try: return run(a) if a.action=="run" else watch(a)
    except KeyboardInterrupt: return 130
    except Exception as e: print(f"ERROR: {e}",file=sys.stderr); return 1
if __name__=="__main__": sys.exit(main())
