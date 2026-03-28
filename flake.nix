{
  description = "COSMO App: The CLI orchestrator and Settings generator";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";
    flake-parts.url = "github:hercules-ci/flake-parts";
  };

  outputs = inputs @ {
    flake-parts,
    nixpkgs,
    ...
  }:
    flake-parts.lib.mkFlake {inherit inputs;} {
      systems = ["x86_64-linux"];

      perSystem = {pkgs, ...}: {
        packages = {
          default = pkgs.writers.writePython3Bin "cosmo" {} (builtins.readFile ./cosmo.py);
        };

        devShells.default = pkgs.mkShell {
          buildInputs = [pkgs.python3];
        };
      };
    };
}
