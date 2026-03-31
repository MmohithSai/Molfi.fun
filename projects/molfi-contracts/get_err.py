import subprocess
out = subprocess.run(['poetry', 'run', 'python', '-c', 'import sys; from smart_contracts.market_oracle.deploy_config import deploy; deploy()'], capture_output=True, text=True)
with open('get_err.txt', 'w', encoding='utf-8') as f:
    f.write(out.stderr)
