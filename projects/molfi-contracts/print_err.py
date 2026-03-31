import subprocess
import re

out = subprocess.run(['poetry', 'run', 'puyapy', 'smart_contracts/market_oracle/contract.py'], capture_output=True, text=True)
err = out.stdout
clean = re.sub(r'\x1b\[[0-9;]*m', '', err)
with open('clean_err.txt', 'w', encoding='utf-8') as f:
    f.write(clean)
