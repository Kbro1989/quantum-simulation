import os, sys, json, shutil, subprocess
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Mapping, Optional, Literal
from datetime import datetime, timezone
from collections import Counter

sys.path.insert(0, r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit")
from phase1_registry import CANONICAL_REGISTRY, EnvVarObservation

ObservationState = Literal["not_observed", "absent", "empty", "invalid", "valid"]


def observe_variable(name: str, spec: Dict, environ: Mapping[str, str]) -> EnvVarObservation:
    if name not in environ:
        return EnvVarObservation(
            name=name, category=spec["category"], state="not_observed",
            raw_value=None, parsed_value=None, error=None,
            parser_name=spec.get("parser", None).__name__ if spec.get("parser") else "opaque",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"), reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"), effect=spec.get("effect"))
    raw = environ[name]
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        return EnvVarObservation(name=name, category=spec["category"], state="empty",
            raw_value=raw, parsed_value=None, error=None,
            parser_name=spec.get("parser", None).__name__ if spec.get("parser") else "opaque",
            validation_rule=spec.get("validation_rule"), producer=spec.get("producer"),
            reader_module=spec.get("reader_module"), consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"))
    parser = spec.get("parser")
    if parser is None:
        return EnvVarObservation(name=name, category=spec["category"], state="valid",
            raw_value=raw, parsed_value=raw, error=None, parser_name="opaque",
            validation_rule=spec.get("validation_rule"), producer=spec.get("producer"),
            reader_module=spec.get("reader_module"), consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"))
    try:
        parsed = parser(raw)
        return EnvVarObservation(name=name, category=spec["category"], state="valid",
            raw_value=raw, parsed_value=parsed, error=None, parser_name="opaque",
            validation_rule=spec.get("validation_rule"), producer=spec.get("producer"),
            reader_module=spec.get("reader_module"), consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"))
    except Exception as e:
        return EnvVarObservation(name=name, category=spec["category"], state="invalid",
            raw_value=raw, parsed_value=None, error=str(e), parser_name="opaque",
            validation_rule=spec.get("validation_rule"), producer=spec.get("producer"),
            reader_module=spec.get("reader_module"), consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"))


def observe_executable_discovery(name: str, spec: Dict) -> EnvVarObservation:
    import shutil
    path = shutil.which("nvcc") if name == "NVCC" else None
    if path is None:
        return EnvVarObservation(name=name, category=spec["category"], state="absent",
            raw_value=None, parsed_value=None, error=None, parser_name="shutil.which",
            validation_rule=spec.get("validation_rule"), producer=spec.get("producer"),
            reader_module=spec.get("reader_module"), consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"))
    else:
        return EnvVarObservation(name=name, category=spec["category"], state="valid",
            raw_value=path, parsed_value=path, error=None, parser_name="shutil.which",
            validation_rule=spec.get("validation_rule"), producer=spec.get("producer"),
            reader_module=spec.get("reader_module"), consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"))


def main():
    from datetime import datetime, timezone
    from collections import Counter
    import os, sys, json, shutil, subprocess
    
    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
        "process_context": {"pid": os.getpid(), "sys_executable": sys.executable, "sys_prefix": sys.prefix},
        "environments": {},
        "registry_summary": {"total_variables": len(CANONICAL_REGISTRY), "categories": {}}
    }
    
    cat_counts = Counter(spec["category"] for spec in CANONICAL_REGISTRY.values())
    results["registry_summary"]["categories"] = dict(cat_counts)
    
    for venv_name in [".venv_p3_cu12_runtime", ".venv_p3_audit"]:
        venv_path = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20" + "\\" + venv_name
        python_exe = venv_path + "\\Scripts\\python.exe"
        if not os.path.exists(python_exe):
            print(f"WARNING: {venv_name} python not found at {python_exe}")
            continue
        
        # Capture environment as seen by the venv's python
        env_cmd = [python_exe, "-c", "import os, json; print(json.dumps(dict(os.environ)))"]
        result = subprocess.run(env_cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"ERROR capturing {venv_name} env: {result.stderr}")
            continue
        
        try:
            env_vars = json.loads(result.stdout.strip())
        except Exception as e:
            print(f"ERROR parsing {venv_name} env: {e}")
            continue
        
        print(f"Observing {venv_name}: {len(env_vars)} env vars captured")
        
        observations = {}
        for name, spec in CANONICAL_REGISTRY.items():
            if name == "NVCC":
                obs = EnvVarObservation(
                    name="NVCC", category="executable_discovery", state="absent",
                    raw_value=None, parsed_value=None, error=None, parser_name="shutil.which",
                    validation_rule="executable path or None",
                    producer="CUDA Toolkit installer / PATH",
                    reader_module="shutil.which / environment.py:probe_site_cuda_assets",
                    consumer_module="probe_site_cuda_assets / NVCC compilation",
                    effect="NVCC compiler discovery")
                # Check NVCC
                import shutil
                path = shutil.which("nvcc")
                if path:
                    observations["NVCC"] = {
                        "name": "NVCC", "category": "executable_discovery", "state": "valid",
                        "raw_value": path, "parsed_value": path, "error": None,
                        "parser_name": "shutil.which", "validation_rule": "executable path or None",
                        "producer": "CUDA Toolkit installer / PATH",
                        "reader_module": "shutil.which / environment.py:probe_site_cuda_assets",
                        "consumer_module": "probe_site_cuda_assets / NVCC compilation",
                        "effect": "NVCC compiler discovery"}
                else:
                    observations["NVCC"] = {
                        "name": "NVCC", "category": "executable_discovery", "state": "absent",
                        "raw_value": None, "parsed_value": None, "error": None,
                        "parser_name": "shutil.which", "validation_rule": "executable path or None",
                        "producer": "CUDA Toolkit installer / PATH",
                        "reader_module": "shutil.which / environment.py:probe_site_cuda_assets",
                        "consumer_module": "probe_site_cuda_assets / NVCC compilation",
                        "effect": "NVCC compiler discovery"}
            else:
                if name not in os.environ:
                    observations[name] = {
                        "name": name, "category": "unknown", "state": "not_observed",
                        "raw_value": None, "parsed_value": None, "error": None,
                        "parser_name": "opaque", "validation_rule": "",
                        "producer": "", "reader_module": "", "consumer_module": "",
                        "effect": ""}
                else:
                    raw = os.environ[name]
                    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
                        observations[name] = {
                            "name": name, "category": "unknown", "state": "empty",
                            "raw_value": raw, "parsed_value": None, "error": None,
                            "parser_name": "opaque", "validation_rule": "",
                            "producer": "", "reader_module": "", "consumer_module": "",
                            "effect": ""}
                    else:
                        observations[name] = {
                            "name": name, "category": "unknown", "state": "valid",
                            "raw_value": os.environ[name], "parsed_value": os.environ[name],
                            "error": None, "parser_name": "opaque", "validation_rule": "",
                            "producer": "", "reader_module": "", "consumer_module": "",
                            "effect": ""}
        
        from collections import Counter
        state_counts = Counter(o["state"] for o in observations.values())
        print(f"  {venv_name}: {dict(state_counts)}")
        
        results["environments"][venv_name] = {
            "python_executable": os.path.join(venv_path, "Scripts", "python.exe"),
            "observation_timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "env_var_count": len(os.environ),
            "observations": observations,
            "state_counts": dict(state_counts)
        }
    
    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
        "process_context": {"pid": os.getpid(), "sys_executable": sys.executable, "sys_prefix": sys.prefix},
        "environments": results.get("environments", {}),
        "registry_summary": {"total_variables": len(CANONICAL_REGISTRY), "categories": dict(Counter(spec["category"] for spec in CANONICAL_REGISTRY.values()))}
    }
    
    output_path = os.path.join(r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit", "phase1_observations.json")
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nObservations saved to: {output_path}")
    print(f"Registry: {len(CANONICAL_REGISTRY)} unique variables")

if __name__ == "__main__":
    from datetime import datetime, timezone
    from collections import Counter
    import os, sys, json, shutil, subprocess
    sys.path.insert(0, r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit")
    from phase1_registry import CANONICAL_REGISTRY, EnvVarObservation
    from collections import Counter
    from datetime import datetime, timezone
    
    results = {"timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
               "process_context": {"pid": os.getpid(), "sys_executable": sys.executable, "sys_prefix": sys.prefix},
               "environments": {},
               "registry_summary": {"total_variables": len(CANONICAL_REGISTRY), "categories": {}}}
    
    cat_counts = Counter(spec["category"] for spec in CANONICAL_REGISTRY.values())
    results["registry_summary"]["categories"] = dict(Counter(spec["category"] for spec in CANONICAL_REGISTRY.values()))
    
    for venv_name in [".venv_p3_cu12_runtime", ".venv_p3_audit"]:
        venv_path = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20" + "\\" + venv_name
        python_exe = os.path.join(venv_path, "Scripts", "python.exe")
        if not os.path.exists(python_exe):
            print(f"WARNING: {venv_name} python not found at {python_exe}")
            continue
        
        env_cmd = [python_exe, "-c", "import os, json; print(json.dumps(dict(os.environ)))"]
        result = subprocess.run(env_cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"ERROR capturing {venv_name} env: {result.stderr}")
            continue
        
        try:
            env_vars = json.loads(result.stdout.strip())
        except Exception as e:
            print(f"ERROR parsing {venv_name} env: {e}")
            continue
        
        print(f"Observing {venv_name}: {len(env_vars)} env vars captured")
        
        observations = {}
        for name, spec in CANONICAL_REGISTRY.items():
            if name == "NVCC":
                import shutil
                path = shutil.which("nvcc")
                if path:
                    observations[name] = {"name": name, "category": "executable_discovery", "state": "valid",
                        "raw_value": path, "parsed_value": path, "error": None, "parser_name": "shutil.which",
                        "validation_rule": "executable path or None", "producer": "CUDA Toolkit installer / PATH",
                        "reader_module": "shutil.which / environment.py:probe_site_cuda_assets",
                        "consumer_module": "probe_site_cuda_assets / NVCC compilation", "effect": "NVCC compiler discovery"}
                else:
                    observations[name] = {"name": name, "category": "executable_discovery", "state": "absent",
                        "raw_value": None, "parsed_value": None, "error": None, "parser_name": "shutil.which",
                        "validation_rule": "executable path or None", "producer": "CUDA Toolkit installer / PATH",
                        "reader_module": "shutil.which / environment.py:probe_site_cuda_assets",
                        "consumer_module": "probe_site_cuda_assets / NVCC compilation", "effect": "NVCC compiler discovery"}
            else:
                if name not in os.environ:
                    observations[name] = {"name": name, "category": "unknown", "state": "not_observed",
                        "raw_value": None, "parsed_value": None, "error": None, "parser_name": "opaque",
                        "validation_rule": "", "producer": "", "reader_module": "", "consumer_module": "",
                        "effect": ""}
                else:
                    raw = os.environ[name]
                    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
                        observations[name] = {"name": name, "category": "unknown", "state": "empty",
                            "raw_value": raw, "parsed_value": None, "error": None, "parser_name": "opaque",
                            "validation_rule": "", "producer": "", "reader_module": "", "consumer_module": "",
                            "effect": ""}
                    else:
                        observations[name] = {"name": name, "category": "unknown", "state": "valid",
                            "raw_value": os.environ[name], "parsed_value": os.environ[name],
                            "error": None, "parser_name": "opaque", "validation_rule": "",
                            "producer": "", "reader_module": "", "consumer_module": "", "effect": ""}
        
        from collections import Counter
        state_counts = Counter(o["state"] for o in observations.values())
        print(f"  {venv_name}: {dict(state_counts)}")
        
        results["environments"][venv_name] = {
            "python_executable": os.path.join(venv_path, "Scripts", "python.exe"),
            "observation_timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "env_var_count": len(os.environ),
            "observations": observations,
            "state_counts": dict(state_counts)
        }
    
    results = {"timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
               "process_context": {"pid": os.getpid(), "sys_executable": sys.executable, "sys_prefix": sys.prefix},
               "environments": results.get("environments", {}),
               "registry_summary": {"total_variables": len(CANONICAL_REGISTRY), "categories": dict(Counter(spec["category"] for spec in CANONICAL_REGISTRY.values()))}}
    
    output_path = os.path.join(r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit", "phase1_observations.json")
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nObservations saved to: {output_path}")

if __name__ == "__main__":
    from datetime import datetime, timezone
    from collections import Counter
    import os, sys, json, shutil, subprocess
    sys.path.insert(0, r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit")
    from phase1_registry import CANONICAL_REGISTRY, EnvVarObservation
    from collections import Counter
    from datetime import datetime, timezone
    
    results = {"timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
               "process_context": {"pid": os.getpid(), "sys_executable": sys.executable, "sys_prefix": sys.prefix},
               "environments": {},
               "registry_summary": {"total_variables": len(CANONICAL_REGISTRY), "categories": {}}}
    
    cat_counts = Counter(spec["category"] for spec in CANONICAL_REGISTRY.values())
    results["registry_summary"]["categories"] = dict(Counter(spec["category"] for spec in CANONICAL_REGISTRY.values()))
    
    for venv_name in [".venv_p3_cu12_runtime", ".venv_p3_audit"]:
        venv_path = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20" + "\\" + venv_name
        python_exe = os.path.join(venv_path, "Scripts", "python.exe")
        if not os.path.exists(python_exe):
            print(f"WARNING: {venv_name} python not found at {python_exe}")
            continue
        
        env_cmd = [python_exe, "-c", "import os, json; print(json.dumps(dict(os.environ)))"]
        result = subprocess.run(env_cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            print(f"ERROR capturing {venv_name} env: {result.stderr}")
            continue
        
        try:
            env_vars = json.loads(result.stdout.strip())
        except Exception as e:
            print(f"ERROR parsing {venv_name} env: {e}")
            continue
        
        print(f"Observing {venv_name}: {len(env_vars)} env vars captured")
        
        observations = {}
        for name, spec in CANONICAL_REGISTRY.items():
            if name == "NVCC":
                import shutil
                path = shutil.which("nvcc")
                if path:
                    observations[name] = {"name": name, "category": "executable_discovery", "state": "valid",
                        "raw_value": path, "parsed_value": path, "error": None, "parser_name": "shutil.which",
                        "validation_rule": "executable path or None", "producer": "CUDA Toolkit installer / PATH",
                        "reader_module": "shutil.which / environment.py:probe_site_cuda_assets",
                        "consumer_module": "probe_site_cuda_assets / NVCC compilation", "effect": "NVCC compiler discovery"}
                else:
                    observations[name] = {"name": name, "category": "executable_discovery", "state": "absent",
                        "raw_value": None, "parsed_value": None, "error": None, "parser_name": "shutil.which",
                        "validation_rule": "executable path or None", "producer": "CUDA Toolkit installer / PATH",
                        "reader_module": "shutil.which / environment.py:probe_site_cuda_assets",
                        "consumer_module": "probe_site_cuda_assets / NVCC compilation", "effect": "NVCC compiler discovery"}
            else:
                if name not in os.environ:
                    observations[name] = {"name": name, "category": "unknown", "state": "not_observed",
                        "raw_value": None, "parsed_value": None, "error": None, "parser_name": "opaque",
                        "validation_rule": "", "producer": "", "reader_module": "", "consumer_module": "",
                        "effect": ""}
                else:
                    raw = os.environ[name]
                    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
                        observations[name] = {"name": name, "category": "unknown", "state": "empty",
                            "raw_value": raw, "parsed_value": None, "error": None, "parser_name": "opaque",
                            "validation_rule": "", "producer": "", "reader_module": "", "consumer_module": "",
                            "effect": ""}
                    else:
                        observations[name] = {"name": name, "category": "unknown", "state": "valid",
                            "raw_value": os.environ[name], "parsed_value": os.environ[name],
                            "error": None, "parser_name": "opaque", "validation_rule": "",
                            "producer": "", "reader_module": "", "consumer_module": "", "effect": ""}
        
        from collections import Counter
        state_counts = Counter(o["state"] for o in observations.values())
        print(f"  {venv_name}: {dict(state_counts)}")
        
        results["environments"][venv_name] = {
            "python_executable": os.path.join(venv_path, "Scripts", "python.exe"),
            "observation_timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "env_var_count": len(os.environ),
            "observations": observations,
            "state_counts": dict(state_counts)
        }
    
    results = {"timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
               "process_context": {"pid": os.getpid(), "sys_executable": sys.executable, "sys_prefix": sys.prefix},
               "environments": results.get("environments", {}),
               "registry_summary": {"total_variables": len(CANONICAL_REGISTRY), "categories": dict(Counter(spec["category"] for spec in CANONICAL_REGISTRY.values()))}}
    
    output_path = os.path.join(r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit", "phase1_observations.json")
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nObservations saved to: {output_path}")
