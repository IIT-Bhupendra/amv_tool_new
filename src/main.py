from runner import run_validation
import json

if __name__ == "__main__":
    results = run_validation()
    print("Validation Metrics:")
    print(json.dumps(results, indent=2))
