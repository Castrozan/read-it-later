{
  config,
  lib,
  pkgs,
  ...
}:
let
  inherit (config.home) homeDirectory username;
  rilAgent = pkgs.writeShellScriptBin "ril-agent" ''
    export RIL_AGENT_REMOTE_PROMPT=${./remote-prompt.md}
    exec ${pkgs.python312}/bin/python3 ${./.}/ril_agent.py "$@"
  '';
in
{
  options.programs.ril.agent.skillDirectories = lib.mkOption {
    type = lib.types.listOf lib.types.str;
    description = "Skill and project directories available to the read-it-later agent.";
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
      modelByHarness.codex = "gpt-6.2-sol";
      reasoningEffort = "medium";
      permissionMode = "bypassPermissions";
      onDemand = true;
      idleTimeoutMinutes = 120;
      dailySessionRotation = true;
      heartbeatInterval = "* * * * *";
      heartbeatGateCommand = "${rilAgent}/bin/ril-agent due";
      heartbeatPrompt = builtins.readFile ./prompt.md;
      personality = builtins.readFile ./personality.md;
      inherit (config.programs.ril.agent) skillDirectories;
    };

    launchd.agents.ril-agent-wake = {
      enable = true;
      config = {
        ProgramArguments = [
          "${rilAgent}/bin/ril-agent"
          "wake"
        ];
        EnvironmentVariables.PATH = "/etc/profiles/per-user/${username}/bin:/run/current-system/sw/bin:/usr/bin:/bin";
        WatchPaths = [ "${homeDirectory}/vault/ReadItLater Inbox" ];
        ThrottleInterval = 60;
        StandardErrorPath = "${homeDirectory}/Library/Logs/ril-agent-wake.log";
      };
    };
  };
}
