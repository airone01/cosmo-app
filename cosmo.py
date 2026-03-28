import json
import os
import sys


def prompt_user(key, prop):
    title = prop.get("title", key)
    desc = prop.get("description", "")
    prop_type = prop.get("type", "string")
    default = prop.get("default")

    print(f"\n--- {title} ---")
    if desc:
        print(f"Info: {desc}")

    if prop_type == "boolean":
        def_str = "Y/n" if default else "y/N"
        while True:
            ans = input(f"Enable? [{def_str}]: ").strip().lower()
            if not ans:
                return default
            if ans in ["y", "yes"]:
                return True
            if ans in ["n", "no"]:
                return False
            print("Please enter 'y' or 'n'.")

    elif prop_type in ["integer", "number"]:
        while True:
            ans = input(f"Value [{default}]: ").strip()
            if not ans:
                return default
            try:
                return int(ans)
            except ValueError:
                print("Please enter a valid number.")

    else:  # String
        ans = input(f"Value [{default}]: ").strip()
        if not ans:
            return default
        return ans


def build_config(schema_node):
    if schema_node.get("type") == "object" and "properties" in schema_node:
        out = {}
        for k, v in schema_node["properties"].items():
            # Silently inject system requirements without asking the user
            if k == "schemaVersion":
                out[k] = v.get("default", 1)
                continue

            # Recurse into nested categories (like 'desktop' -> 'gnome')
            if v.get("type") == "object":
                print("\n=======================")
                print(f" CATEGORY: {k.upper()}")
                print("=======================")
                out[k] = build_config(v)
            else:
                out[k] = prompt_user(k, v)
        return out
    return {}


def main():
    schema_path = "cosmo-schema.json"
    output_path = "cosmo.json"

    # 1. Load the Schema
    if not os.path.exists(schema_path):
        print(f"Error: Could not find '{schema_path}'.")
        print("Please copy it from the cosmo-os repository.")
        sys.exit(1)

    with open(schema_path, "r") as f:
        try:
            schema = json.load(f)
        except json.JSONDecodeError:
            print("Error: Invalid JSON schema file.")
            sys.exit(1)

    print(f"Loaded Schema: {schema.get('title', 'Unknown')}")

    # 2. Build the configuration interactively
    user_config = build_config(schema)

    # 3. Save the result
    with open(output_path, "w") as f:
        json.dump(user_config, f, indent=2)

    print(f"\n[SUCCESS] Configuration saved to {output_path}")

    # 4. Optional: Trigger the rebuild
    print("\nTo apply this configuration, move the JSON file and run:")
    print("  sudo cp cosmo.json /etc/cosmo/cosmo.json")
    print("  sudo nixos-rebuild switch --flake /etc/cosmo/#default")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted by user.")
        sys.exit(1)
