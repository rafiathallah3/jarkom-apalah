import threading
import subprocess
import time

def run_client(i):
    print(f"Client {i} starting...")
    result = subprocess.run(['python', 'client.py', 'udp'], capture_output=True, text=True)
    print(f"=== Client {i} Output ===")
    print(result.stdout)
    
threads = []
for i in range(5):
    t = threading.Thread(target=run_client, args=(i,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()
