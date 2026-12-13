---
max_turns: 12
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
---

请审查下面这段 C# 代码中的注释和文档，按团队规范指出所有问题，并给出修正后的完整代码。补充背景：`Name` 为空时界面回退显示订单号；本地化文案统一从 `Resources.Order.Name` 读取，不要在代码内拼接。

```csharp
namespace Contoso.Orders;

public class OrderDisplay
{
    /// <summary>Gets or sets the name.</summary>
    public string? Name { get; set; }

    // 把名称转成小写
    private string Normalize(string name)
    {
        return name.ToLowerInvariant();
    }

    /* 旧实现，暂时保留
    private string BuildLegacyName()
    {
        return Name ?? string.Empty;
    }
    */

    // TODO: 优化
    private void CacheName()
    {
    }
}
```
