{
  config,
  lib,
  pkgs,
  ...
}:
let
  inherit (config.home) homeDirectory username;
  captureDirectory = "${homeDirectory}/vault/ReadItLater Inbox";
  commandPath = "/etc/profiles/per-user/${username}/bin:/run/current-system/sw/bin:/usr/bin:/bin";
  rilAgent = pkgs.writeShellScriptBin "ril-agent" ''
    export RIL_AGENT_REMOTE_PROMPT=${(pkgs.liveCheckoutPath or (path: "${path}")) ./remote-prompt.md}
    export RIL_AGENT_NOTIFICATION_COMMAND=${lib.escapeShellArg config.programs.ril.agent.notificationCommand}
    exec ${pkgs.python312}/bin/python3 ${
      (pkgs.liveCheckoutPath or (path: "${path}")) ./.
    }/ril_agent.py "$@"
  '';
in
{
  options.programs.ril.agent = {
    skillDirectories = lib.mkOption {
      type = lib.types.listOf lib.types.str;
      description = "Skill and project directories available to the read-it-later agent.";
    };
    notificationCommand = lib.mkOption {
      type = lib.types.str;
      default = "";
      description = "Command given the agent name and a message when a question waits. Empty uses the macOS desktop.";
    };
  };

  config = {
    home.packages = [ rilAgent ];

    home.file = {
      ".local/share/ril-agent/personality.md".source = ./personality.md;
      ".local/share/ril-agent/prompt.md".source = ./prompt.md;
    };

    clawde.agents.ril = {
      harness = "claude";
      model = "opus";
      modelByHarness.codex = "gpt-5.6-terra";
      reasoningEffort = "medium";
      permissionMode = "bypassPermissions";
      onDemand = true;
      idleTimeoutMinutes = 15;
      dailySessionRotation = true;
      heartbeatInterval = "* * * * *";
      heartbeatGateCommand = "${rilAgent}/bin/ril-agent due";
      heartbeatPrompt = builtins.readFile ./prompt.md;
      personality = builtins.readFile ./personality.md;
      inherit (config.programs.ril.agent) skillDirectories;
    };

    launchd.agents.ril-agent-wake = lib.mkIf pkgs.stdenv.hostPlatform.isDarwin {
      enable = true;
      config = {
        ProgramArguments = [
          "${rilAgent}/bin/ril-agent"
          "wake"
        ];
        EnvironmentVariables.PATH = commandPath;
        WatchPaths = [ captureDirectory ];
        ThrottleInterval = 60;
        StandardErrorPath = "${homeDirectory}/Library/Logs/ril-agent-wake.log";
      };
    };

    systemd.user = lib.mkIf pkgs.stdenv.hostPlatform.isLinux {
      paths.ril-agent-wake = {
        Unit.Description = "Watch for new read-it-later captures";
        Path.PathChanged = captureDirectory;
        Install.WantedBy = [ "default.target" ];
      };
      services.ril-agent-wake = {
        Unit.Description = "Wake the read-it-later agent";
        Service = {
          Type = "oneshot";
          ExecStart = "${rilAgent}/bin/ril-agent wake";
          Environment = "PATH=${commandPath}";
        };
      };
    };
  };
}
