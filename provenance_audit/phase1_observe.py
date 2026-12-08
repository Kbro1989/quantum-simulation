"""
Phase 1: Five-State Environment Observation

Observes all registered variables in both environments using the five-state model:
- not_observed: No observation was performed
- absent: Variable does not exist in environment mapping
- empty: Variable exists but is empty/whitespace-only
- invalid: Value exists but fails validation
- valid: Value exists and passes validation
"""

from __future__ import annotations

import os
import sys
import json
import shutil
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Literal
from datetime import datetime, timezone
from pathlib import Path

# Import the canonical registry
sys.path.insert(0, r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit")
from phase1_registry import CANONICAL_REGISTRY, EnvVarObservation, ObservationState

# ============================================================
# Five-State Observer
# ============================================================

ObservationState = Literal["not_observed", "absent", "empty", "invalid", "valid"]


def observe_variable(name: str, spec: Dict, environ: Mapping[str, str]) -> EnvVarObservation:
    """Observe a single variable in the five-state model."""
    
    if name not in environ:
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="not_observed",
            raw_value=None,
            parsed_value=None,
            error=None,
            parser_name=spec.get("parser", None).__name__ if spec.get("parser") else "opaque",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )
    
    raw = environ[name]
    
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="empty",
            raw_value=raw,
            parsed_value=None,
            error=None,
            parser_name=spec.get("parser", None).__name__ if spec.get("parser") else "opaque",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )
    
    # Try to parse if parser exists
    parser = spec.get("parser")
    if parser is None:
        # Opaque string - always valid if non-empty
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="valid",
            raw_value=raw,
            parsed_value=raw,
            error=None,
            parser_name="opaque",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )
    
    try:
        parsed = parser(raw)
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="valid",
            raw_value=raw,
            parsed_value=parsed,
            error=None,
            parser_name=spec.get("parser", None).__name__ if spec.get("parser") else "opaque",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )
    except Exception as e:
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="invalid",
            raw_value=raw,
            parsed_value=None,
            error=str(e),
            parser_name=spec.get("parser", None).__name__ if spec.get("parser") else "opaque",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )


def observe_environment(environ: Mapping[str, str], registry: Dict) -> Dict[str, Any]:
    """Observe all registered variables in an environment."""
    observations = {}
    for name, spec in registry.items():
        observations[name] = observe_variable(name, spec, environ)
    return observations


def observe_executable_discovery(name: str, spec: Dict) -> EnvVarObservation:
    """Observe an executable discovery (e.g., NVCC via shutil.which)."""
    path = shutil.which("nvcc") if name == "NVCC" else None
    
    if path is None:
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="absent",
            raw_value=None,
            parsed_value=None,
            error=None,
            parser_name="shutil.which",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )
    else:
        return EnvVarObservation(
            name=name,
            category=spec["category"],
            state="valid",
            raw_value=path,
            parsed_value=path,
            error=None,
            parser_name="shutil.which",
            validation_rule=spec.get("validation_rule"),
            producer=spec.get("producer"),
            reader_module=spec.get("reader_module"),
            consumer_module=spec.get("consumer_module"),
            effect=spec.get("effect"),
        )


def observe_process_context() -> Dict[str, Any]:
    """Capture process context per the provenance contract."""
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
        "pid": os.getpid(),
        "sys_executable": sys.executable,
        "sys_prefix": sys.prefix,
        "sys_base_prefix": sys.base_prefix,
        "sys_path": sys.path[:10],  # first 10 entries
        "sys_flags": {
            "no_user_site": sys.flags.no_user_site,
            "utf8_mode": sys.flags.utf8_mode,
            "isolated": sys.flags.isolated,
        },
        "os": {
            "name": os.name,
            "platform": sys.platform,
        },
        "os_environ_sample": {k: v for k, v in list(os.environ.items())[:5]},
    }


# ============================================================
# Main: Observe Both Environments
# ============================================================

if __name__ == "__main__":
    from datetime import datetime, timezone
    
    # Import canonical registry
    sys.path.insert(0, r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit")
    from phase1_registry import CANONICAL_REGISTRY
    
    audit_dir = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20\provenance_audit"
    
    results = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
        "process_context": observe_process_context(),
        "environments": {},
        "registry_summary": {
            "total_variables": len(CANONICAL_REGISTRY),
            "categories": {}
        }
    }
    
    # Count categories
    from collections import Counter
    cat_counts = Counter(spec["category"] for spec in CANONICAL_REGISTRY.values())
    results["registry_summary"]["categories"] = dict(cat_counts)
    
    # Observe each environment
    for venv_name in [".venv_p3_cu12_runtime", ".venv_p3_audit"]:
        venv_path = r"C:\Users\krist\Desktop\quantum-simulation-cpd-audit-2026-11-20" + "\\" + venv_name
        python_exe = venv_path + "\\Scripts\\python.exe"
        
        if not os.path.exists(python_exe):
            print(f"WARNING: {venv_name} python not found at {python_exe}")
            continue
        
        # Capture environment as seen by the venv's python
        env_cmd = f'"{python_exe}" -c "import os, json; print(json.dumps(dict(os.environ)))"'
        import subprocess
        result = subprocess.run(["cmd", "/c", env_cmd], capture_output=True, text=True, timeout=30)
        
        if result.returncode != 0:
            print(f"ERROR capturing {venv_name} env: {result.stderr}")
            continue
        
        try:
            env_vars = json.loads(result.stdout.strip())
        except Exception as e:
            print(f"ERROR parsing {venv_name} env: {e}")
            continue
        
        print(f"Observing {venv_name}: {len(env_vars)} env vars captured")
        
        # Observe all registered variables
        observations = {}
        for name, spec in CANONICAL_REGISTRY.items():
            if name == "NVCC":
                obs = observe_executable_discovery(name, CANONICAL_REGISTRY[name])
            else:
                obs = observe_variable(name, CANONICAL_REGISTRY[name], env_vars)
            observations[name] = obs.to_dict()
        
        # Count states
        state_counts = Counter(o["state"] for o in observations.values())
        
        audit["environments"][venv_name] = {
            "python_executable": python_exe,
            "observation_timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "env_var_count": len(env_vars),
            "observations": observations,
            "state_counts": dict(state_counts)
        }
        
        print(f"  {venv_name}: {dict(state_counts)}")
    
    # Save results
    output_path = os.path.join(audit_dir, "phase1_observations.json")
    with open(output_path, 'w') as f:
        json.dump(audit, f, indent=2)
    
    print(f"\nObservations saved to: {output_path}")
    print(f"Registry: {len(CANONICAL_REGISTRY)} unique variables")
    print(f"Categories: {dict(Counter(spec['category'] for spec in CANONICAL_REGISTRY.values()))}")
