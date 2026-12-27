{
  pkgs,
  forgePythonPath ? null,
  machineName ? "",
  repositoryName ? "read-it-later",
}:
let
  runtimePath = pkgs.lib.makeBinPath [
    pkgs.curl
    pkgs.gh
    pkgs.git
    pkgs.glab
    pkgs.openssh
    pkgs.yt-dlp
  ];
  shellArgument = pkgs.lib.escapeShellArg;
  forgeEnvironment = pkgs.lib.optionalString (forgePythonPath != null) ''
    export PYTHONPATH=${shellArgument "${forgePythonPath}"}''${PYTHONPATH:+:$PYTHONPATH}
  '';
in
pkgs.writeShellScriptBin "ril" ''
  export PATH="${runtimePath}''${PATH:+:$PATH}"
  ${forgeEnvironment}
  export RIL_MACHINE_NAME=${shellArgument machineName}
  export RIL_REPOSITORY_NAME=${shellArgument repositoryName}
  exec ${pkgs.python312}/bin/python ${
    (pkgs.liveCheckoutPath or (path: "${path}")) ./ril_cli
  }/ril.py "$@"
''
