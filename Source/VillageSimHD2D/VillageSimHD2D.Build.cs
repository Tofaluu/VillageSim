using UnrealBuildTool;

public class VillageSimHD2D : ModuleRules
{
	public VillageSimHD2D(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] {
			"Core",
			"CoreUObject",
			"Engine",
			"InputCore",
			"EnhancedInput",
			"AIModule",
			"NavigationSystem",
			"UMG",
			"Paper2D",
			"PaperZD",
			"HTTP",
			"Json",
			"JsonUtilities"
		});

		PrivateDependencyModuleNames.AddRange(new string[] {
			"Slate",
			"SlateCore"
		});

		if (Target.Type == TargetType.Game)
		{
			RuntimeDependencies.Add("$(ProjectDir)/data/...", StagedFileType.NonUFS);
			RuntimeDependencies.Add("$(ProjectDir)/prompts/...", StagedFileType.NonUFS);
			RuntimeDependencies.Add("$(ProjectDir)/schemas/...", StagedFileType.NonUFS);
		}
	}
}
