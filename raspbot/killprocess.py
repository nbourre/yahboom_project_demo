import subprocess

def kill_process():
        try:
            # Use pgrep to find the target script process
            result = subprocess.run(['pgrep', '-f', '/home/pi/project_demo/raspbot/raspbot.pyc'], capture_output=True, text=True, check=True)
            pids = result.stdout.strip().split('\n')
            # Iterate through all matched PIDs
            for pid in pids:
                try:
                    # Terminate process
                    subprocess.run(['kill', pid], check=True)
                    print(f"Process {pid} has been terminated.")
                except subprocess.CalledProcessError:
                    print(f"Failed to terminate process {pid}.")
        except subprocess.CalledProcessError:
            print("No matching processes found.")

if __name__ == "__main__":
    kill_process()
