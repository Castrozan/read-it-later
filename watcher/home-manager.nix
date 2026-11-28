{ config, lib, ... }:
{
  options.programs.ril.watcher.skillDirectories = lib.mkOption {
    type = lib.types.listOf lib.types.str;
    description = "Skill and project directories available to the RIL watcher.";
  };

  config.clawde.agents.ril-watcher = {
    harness = "claude";
    model = "sonnet";
    permissionMode = "bypassPermissions";
    reasoningEffort = "high";
    launchOnTrigger = true;
    dailySessionRotation = true;
    launchGateIntervalSeconds = 1800;
    heartbeatGateCommand = "clawde-heartbeat-change-gate --label ril --retries-while-pending 2 --probe 'ril probe'";
    heartbeatPrompt = builtins.readFile ./prompt.md;
    personality = builtins.readFile ./personality.md;
    inherit (config.programs.ril.watcher) skillDirectories;
  };
}
