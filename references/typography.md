# 已批准页字体还原与实测

适用于 Windows 本机 PowerPoint、pwsh、Python（fontTools、lxml、Pillow、numpy、pymupdf）。从 contest-ppt-generator 目录运行，路径按项目替换。使用新输出目录，保留输入。禁止 python -O，检查依赖 assert。

1. 同倍率查看批准稿和原文件真实渲染。逐角色登记中西文字形、笔画对比、宽度、字重、数字、字号、字距、行距、基线、色标、阴影、描边与光晕。把照片、书法、面板、高光和普通文字分开。确认没有可用原生字形时才提取特殊艺术字，记录透明度和编辑限制。渐变底禁止用单色块覆盖。
2. 用候选家族名查 Windows 系统与用户字体。按文件、TTC 索引和 PostScript 名选字重，对照实际样字。缺字或缺家族先更换合法候选并复测。
3. 按独立拆层协议制作，普通文字用原生框。项目生成器先产生基稿，再按下列命令精修。plan.json 的键依次是 ppt/slides/slide1.xml 等部件名、唯一对象名。每项含 text 原文和 style 数组，依次是东亚家族、西文家族、pt、粗体和斜体各 0/1、字距 pt、横纵位移各以 96dpi px 计、颜色（六位 RGB、渐变颜色数组或 null 保留）。pad_px 可选，为左对齐框扩出等量左内边距。切勿复制案例参数。使用显式 rPr、defRPr 与语言，避免主题继承。多字体混排按 run 在源生成器处理，禁止整框套单样式。
4. 在 PowerShell 运行示意命令，最后一个参数按实际字体面填写逗号分隔的 PostScript 名。核对 PDF 字体表，渐变字可能转轮廓，需对照 XML 与实图。

    python ../asset-slicer/scripts/font_inventory.py fonts.json "候选家族"
    ./scripts/office_render.ps1 source.pptx before
    python scripts/apply_plan.py source.pptx final.pptx plan.json fonts.json
    python scripts/office_audit.py source.pptx final.pptx control.pptx rendered empty report.json "FaceA,FaceB"

5. 检查报告中的 frame、ink、review 与 PDF 字体。并排比对批准稿、修改前后图，逐项复核高光、首尾字、字距、基线、图注和照片遮挡。出现问题从原件重新生成到新目录。单页和合集分别打开并比图。保留计划、实际渲染和报告。

脚本范围为按部件顺序排列、对象名唯一、显式字号与字体、无旋转或分组的横排文本框。仅对单样式原生框、实色起始文字使用 apply_plan。Office 检查假设媒体及备注不变，对照副本移除顶层文字形状。表格、占位符继承、文字与底色同形状、复杂遮挡、多行混排需按对象另外检查。墨迹差分只能提示可见范围，无法证明每个字完整。无 Office 时记录替代引擎和待验项。


发布前复测字体计划应用、字体扫描、Office 实际渲染与差分报告。使用字体许可允许的字体资源，字体嵌入许可需单独核实。脚本默认只写入字体家族，不嵌入字体文件。异机交付同时提供 PDF，并检查播放机字体。

沙箱可能重定向 LOCALAPPDATA，导致用户字体漏检。遇到已安装字体缺失时，检查该环境变量指向的字体目录，再在获得授权的真实桌面环境复测。

## 脚本验证边界补充

`apply_plan.py`现会拒绝分组、旋转、继承和混合run样式；遇拒绝应修改源生成器，不绕过检查统一样式。`office_render.ps1`的render-engine.json记录实际应用路径，COM名称不代表实际微软Office。结构/墨迹检查不是视觉评分，检查失败需分析，检查通过仍须逐页看图。
