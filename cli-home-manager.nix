{
  config,
  lib,
  pkgs,
  ...
}:
{
  options.programs.ril = {
    forgePythonPath = lib.mkOption {
      type = lib.types.nullOr lib.types.path;
      default = null;
      description = "Python import directory containing the forge provider for group pull requests.";
    };
    machineName = lib.mkOption {
      type = lib.types.str;
      default = "";
      description = "Host name used to recognize local work session dispatches.";
    };
    repositoryName = lib.mkOption {
      type = lib.types.str;
      default = "read-it-later";
      description = "Home-relative checkout for group pull requests and dispatched sessions.";
    };
  };

  config.home.packages = [
    (import ./package.nix {
      inherit pkgs;
      inherit (config.programs.ril)
        forgePythonPath
        machineName
        repositoryName
        ;
    })
  ];
}
