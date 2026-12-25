{
  description = "ReadItLater inbox triage and watcher";
  inputs.nixpkgs.url = "github:nixos/nixpkgs/nixos-26.05";

  outputs =
    { nixpkgs, self, ... }:
    let
      eachSystem = nixpkgs.lib.genAttrs [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];
    in
    {
      lib.makeRil = import ./package.nix;
      homeManagerModules = {
        default = import ./cli-home-manager.nix;
        watcher = import ./watcher/home-manager.nix;
        agent = import ./agent/home-manager.nix;
      };
      skill = ./skills/ril;
      packages = eachSystem (system: {
        default = self.lib.makeRil { pkgs = nixpkgs.legacyPackages.${system}; };
      });
      checks = eachSystem (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          python = pkgs.python312.withPackages (packages: [
            packages.hypothesis
            packages.pytest
          ]);
          rilWithForgePath = self.lib.makeRil {
            inherit pkgs;
            forgePythonPath = ./__tests__;
          };
        in
        {
          forge-path-in-closure = pkgs.runCommand "read-it-later-forge-path-in-closure" { } ''
            forgePythonPath=$(grep -o "^export PYTHONPATH=[^\$]*" ${rilWithForgePath}/bin/ril | cut -d= -f2 | tr -d "'")
            test -n "$forgePythonPath"
            test -f "$forgePythonPath/conftest.py"
            touch "$out"
          '';
          tests =
            pkgs.runCommand "read-it-later-tests"
              {
                nativeBuildInputs = [
                  pkgs.git
                  python
                  self.packages.${system}.default
                ];
              }
              ''
                export HOME="$TMPDIR"
                cp -r ${self} source
                chmod -R u+w source
                cd source
                ril --help
                ril propose --example
                pytest -q -p no:cacheprovider __tests__
                touch "$out"
              '';
        }
      );
    };
}
