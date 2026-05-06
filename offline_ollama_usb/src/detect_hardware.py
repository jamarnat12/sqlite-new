import subprocess
import os
import sys

def detect_cpu_cores():
    return os.cpu_count() or 1

def detect_intel_arc():
    try:
        # Check for Intel VGA/Display controllers
        result = subprocess.run(['lspci', '-nn'], capture_output=True, text=True)
        if result.returncode == 0:
            # Common Intel Arc IDs or just search for Intel + Graphics
            if "Intel" in result.stdout and ("Arc" in result.stdout or "DG2" in result.stdout):
                return True
            # Also check for 8086:56xx or 8086:7dxx which are Arc IDs
            if "[8086:56" in result.stdout or "[8086:7d" in result.stdout:
                return True
    except FileNotFoundError:
        # lspci not found
        pass
    return False

def main():
    cores = detect_cpu_cores()
    has_arc = detect_intel_arc()

    print(f"CORES={cores}")
    print(f"INTEL_ARC={'true' if has_arc else 'false'}")

if __name__ == "__main__":
    main()
