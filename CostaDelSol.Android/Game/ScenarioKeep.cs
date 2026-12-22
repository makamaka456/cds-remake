using CdsHelper.Game.Engine;

namespace CostaDelSol.Droid.Game;

/// <summary>
/// 사람이 만든 시나리오를 잃지 않게 챙긴다 — 앱을 덮어 깔 때와 세이브 폴더를 바꿀 때(<see cref="Scenarios.Adopt"/>).
/// </summary>
public static class ScenarioKeep
{
    private static string TablesOf(string root) => System.IO.Path.Combine(root, "exe-tables");

    /// <summary>챙겨 둔 옛 목록 — 들이기를 마치면 지운다.</summary>
    private static string StashOf(string root) => System.IO.Path.Combine(root, ".scenarios-before-update.json");

    /// <summary>
    /// 표 폴더를 APK 것으로 덮기 전에 옛 시나리오 목록을 한 벌 떠 둔다. 책(<c>scenario-bookN.json</c>)은 APK 에 같은 이름이 없으면
    /// 안 덮이므로 목록만 뜬다. 지난번에 뜬 것이 남아 있으면(도중에 앱이 꺼졌다) 그것이 더 옛것이라 그대로 둔다.
    /// </summary>
    public static void Stash(string root)
    {
        string list = System.IO.Path.Combine(TablesOf(root), "scenarios.json"), stash = StashOf(root);
        try
        {
            if (!File.Exists(list) || File.Exists(stash)) return;
            File.Copy(list, stash + ".part", overwrite: true);
            File.Move(stash + ".part", stash);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { }
    }

    /// <summary>떠 둔 목록에서 사람이 만든 시나리오를 세이브 폴더로 들인다. 못 했으면 남겨 두고 다음에 켤 때 다시 한다.</summary>
    public static int Restore(string root)
    {
        string stash = StashOf(root);
        if (!File.Exists(stash)) return 0;
        try
        {
            int added = Scenarios.Adopt(stash, TablesOf(root), skipShipped: true);
            File.Delete(stash);
            return added;
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { return 0; }
    }

    /// <summary>게임 도중 세이브 폴더가 바뀌었으면 사람이 만든 시나리오를 새 폴더로도 들인다. 켤 때 처음 거는 것이면 할 일이 없다.</summary>
    public static int Follow(string? before, string now)
    {
        if (before == null || before == now) return 0;
        string old = System.IO.Path.Combine(before, "scenarios");
        try { return Scenarios.Adopt(System.IO.Path.Combine(old, "scenarios.json"), old, skipShipped: false); }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException) { return 0; }
    }
}
