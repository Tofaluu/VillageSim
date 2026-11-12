using UnrealBuildTool;
using System.Collections.Generic;

public class VillageSimHD2DEditorTarget : TargetRules
{
	public VillageSimHD2DEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V7;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("VillageSimHD2D");
	}
}
