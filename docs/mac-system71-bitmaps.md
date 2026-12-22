# 早期 Macintosh 中文原盘点阵

本站展示简体 **Macintosh System 7.1** 的仿宋 16／24、楷体 16／24 和黑体 16。字样从软盘的原存 1-bit 位图读取，不是从轮廓栅格化。

## 原盘与边界

- [ClassicMacs 系统软件保存目录](https://classicmacs.sourceforge.io/ssw_en.html) 的 System 7.1 Simplified Chinese IMG 保存件，原 ZIP SHA-256 为 `7302868687596adccdde4d976bced31e1f2e0ee12ff19cf3ba246b1fb54b5d47`。该保存件不能当作经厂商认证的原件。
- [Apple 1993 年 4 月开发者资料，第 38 页](https://www.savagetaylor.com/wp-content/uploads/documents/Apple_Directions/Apple_Direct_1993/Apple_Direct_04-93.pdf#page=38) 记载简体 System 7.1 随开发者 CD 提供；尚未比对这张 CD 的实际文件。仿宋在 Chinese Fonts 10、楷体在 Chinese Fonts 21、黑体 16 在 Chinese Fonts 15。
- HFS 中的 `fbit` 资源提供尺寸和区位段；位图位于数据叉。分别按 16×16／24×24 的原框、每行高位优先读取。各恢复 7,445 个标准 GB2312 映射，含全部 6,763 个汉字；未编码区不猜补。展示不混入系统西文。公开仅包含固定样图和来源，不分发原始盘或完整字体。
- 按同码汉字比较，只去四周空白，不做缩放。与已收较晚 Ikarus Kai／Hei 比，原盘楷体 16、楷体 24、黑体 16 分别只有 2、2,414、3 个汉字同形（各比较 6,763 字）。仿宋 16 对 ISAS 仿宋和人偶仿宋各 0 字同形，仿宋 24 对 HZK24F 仅 1 字同形。重合数不能单独证明设计谱系。原盘文件日期不视为设计日期。

## 只记录为相关版本

- **[Beijing／ISAS 16](https://fonts.resmx.com/fonts/hbf_Beijing16)**：简体早期系统与 Apple 中文语言套件 1.0 保存有同一套北京 16 点；套件的 6,763 个汉字与本条 HBF 原位全同。简体 System 7.1 的另一份「宋体16」与本条 6,156 字同形，作为近似版本。
- **[HZK24S](https://fonts.resmx.com/fonts/hzk_hzk24s)**：System 7.1「宋体24」与 [Apple 1994 年 2 月开发者光盘](https://www.savagetaylor.com/wp-content/uploads/documents/Apple_Directions/Apple_Directions_1994/Apple_Directions_02-94.pdf#page=37) 中 Chinese Language Kit 1.0 的 Song24 数据叉完全相同。与常见 HZK24S 逐点比仅「殊」不同（差 27 点）；金山 Super-CCDOS 5.1 与 Mac 两字不同（「羹」「三」各差 2 点）。这不是设计者或传播方向的证据。
- **[Ikarus Hei 24](https://fonts.resmx.com/fonts/apple_hei_24)**：System 7.1 原盘黑体 24 与后版 6,407／6,763 个共同汉字同形。
- **[Apple 俪宋 16](https://fonts.resmx.com/fonts/apple_lisung_16)**：套件 1.0 的 Taipei 16 与后版俪宋 16 有 12,595／13,061 个共同汉字同形，并非 ETen 同名版本。
