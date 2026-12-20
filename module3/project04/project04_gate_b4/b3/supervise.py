"""Run the loopback-only MCP server alongside the B2 policy-enforcing proxy."""
import os,signal,subprocess,sys,time

def main():
    if os.environ.get("B3_PRIVATE_ONLY") != "yes":
        sys.exit("refusing non-private deployment")
    workers = [subprocess.Popen([sys.executable, "-m", "b3.serve_mcp_private"]),
               subprocess.Popen([sys.executable, "-m", "b3.serve_proxy"])]
    def stop(*_):
        for process in workers:
            if process.poll() is None:process.terminate()
    signal.signal(signal.SIGTERM,stop)
    signal.signal(signal.SIGINT,stop)
    try:
        while all(process.poll() is None for process in workers):
            time.sleep(.4)
    finally:
        stop()
        for process in workers:
            try:process.wait(timeout=6)
            except subprocess.TimeoutExpired:process.kill()
    sys.exit(1)

if __name__ == "__main__":
    main()
