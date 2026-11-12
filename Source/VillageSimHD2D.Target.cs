using UnrealBuildTool;
using System.Collections.Generic;

public class VillageSimHD2DTarget : TargetRules
{
	public VillageSimHD2DTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("VillageSimHD2D");
	}
}
