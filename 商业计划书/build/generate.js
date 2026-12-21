// 中国国际大学生创新大赛商业计划书 —— 妙剪智作（基于 AI_vedio_item 项目）
// 模板：中国国际大学生创新大赛高教主赛道商业计划书（参考模板）.docx
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  ImageRun, Header, Footer, PageNumber, TableOfContents, SectionType,
  NumberFormat, PageBreak, VerticalAlign,
} = require("docx");

const DIR = __dirname;
const BLACK = "000000";
const GRAY_HDR = "F2F2F2";

// ---------- helpers ----------
const zhFont = { ascii: "Times New Roman", hAnsi: "Times New Roman", eastAsia: "宋体" };
const heFont = { ascii: "Arial", hAnsi: "Arial", eastAsia: "黑体" };

function h1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ text, bold: true, size: 32, font: heFont, color: BLACK })],
  });
}
function h2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [new TextRun({ text, bold: true, size: 30, font: heFont, color: BLACK })],
  });
}
function body(text, opts = {}) {
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    indent: { firstLine: 480 },
    spacing: { line: 312, after: 60 },
    children: [new TextRun({ text, size: 24, font: zhFont, color: BLACK, ...opts })],
  });
}
// 段首加粗引导词 + 正文
function bodyLead(lead, rest) {
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    indent: { firstLine: 480 },
    spacing: { line: 312, after: 60 },
    children: [
      new TextRun({ text: lead, size: 24, font: zhFont, color: BLACK, bold: true }),
      new TextRun({ text: rest, size: 24, font: zhFont, color: BLACK }),
    ],
  });
}
// 图题（图下方，居中）
function figCap(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 80, after: 200, line: 280 },
    children: [new TextRun({ text, size: 21, font: zhFont, color: BLACK })],
  });
}
// 表题（表上方，居中，与表格同页）
function tabCap(text) {
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    keepNext: true,
    spacing: { before: 160, after: 80, line: 280 },
    children: [new TextRun({ text, size: 21, font: zhFont, color: BLACK })],
  });
}
function imgP(pathName, w, h) {
  const data = fs.readFileSync(path.join(DIR, pathName));
  const type = pathName.endsWith(".png") ? "png" : "jpg";
  return new Paragraph({
    alignment: AlignmentType.CENTER,
    keepNext: true,
    spacing: { before: 120, after: 40 },
    children: [new ImageRun({ data, type, transformation: { width: w, height: h } })],
  });
}
function spacer(after = 120) {
  return new Paragraph({ spacing: { after }, children: [] });
}

const cellMargins = { top: 60, bottom: 60, left: 100, right: 100 };
function cellP(text, { bold = false, center = false, size = 21, font = zhFont } = {}) {
  return new Paragraph({
    alignment: center ? AlignmentType.CENTER : AlignmentType.LEFT,
    spacing: { line: 276 },
    children: [new TextRun({ text, bold, size, font, color: BLACK })],
  });
}
// widths: 百分比数组；header: string[]；rows: string[][]；centerCols: 需要居中的列索引数组
function tbl(widths, header, rows, centerCols = []) {
  const total = widths.reduce((a, b) => a + b, 0);
  const norm = widths.map((w) => Math.round((w / total) * 100));
  const mkRow = (cells, isHeader) =>
    new TableRow({
      tableHeader: isHeader,
      cantSplit: true,
      children: cells.map((t, i) =>
        new TableCell({
          width: { size: norm[i], type: WidthType.PERCENTAGE },
          margins: cellMargins,
          verticalAlign: VerticalAlign.CENTER,
          shading: isHeader ? { type: ShadingType.CLEAR, fill: GRAY_HDR } : undefined,
          children: [cellP(t, { bold: isHeader, center: isHeader || centerCols.includes(i), font: isHeader ? heFont : zhFont })],
        })
      ),
    });
  return new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    rows: [mkRow(header, true), ...rows.map((r) => mkRow(r, false))],
  });
}

// ---------- 封面 ----------
const coverUnderline = { bottom: { style: BorderStyle.SINGLE, size: 4, color: BLACK } };
const allNoBorders = {
  top: { style: BorderStyle.NONE, size: 0, color: "auto" },
  bottom: { style: BorderStyle.NONE, size: 0, color: "auto" },
  left: { style: BorderStyle.NONE, size: 0, color: "auto" },
  right: { style: BorderStyle.NONE, size: 0, color: "auto" },
  insideHorizontal: { style: BorderStyle.NONE, size: 0, color: "auto" },
  insideVertical: { style: BorderStyle.NONE, size: 0, color: "auto" },
};
function coverRow(label, value) {
  return new TableRow({
    cantSplit: true,
    children: [
      new TableCell({
        width: { size: 30, type: WidthType.PERCENTAGE },
        margins: { top: 140, bottom: 140, left: 100, right: 100 },
        verticalAlign: VerticalAlign.CENTER,
        children: [new Paragraph({
          alignment: AlignmentType.RIGHT,
          spacing: { line: 320 },
          children: [new TextRun({ text: label + "：", bold: true, size: 28, font: heFont, color: BLACK })],
        })],
      }),
      new TableCell({
        width: { size: 70, type: WidthType.PERCENTAGE },
        margins: { top: 140, bottom: 140, left: 120, right: 100 },
        verticalAlign: VerticalAlign.CENTER,
        borders: coverUnderline,
        children: [new Paragraph({
          alignment: AlignmentType.LEFT,
          spacing: { line: 320 },
          children: [new TextRun({ text: value, size: 28, font: zhFont, color: BLACK })],
        })],
      }),
    ],
  });
}
const coverSection = {
  properties: {
    page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1701, right: 1417 } },
  },
  children: [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 2200, after: 240, line: 1012, lineRule: "atLeast" },
      children: [new TextRun({ text: "中国国际大学生创新大赛（高教主赛道）", bold: true, size: 44, font: heFont, color: BLACK })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 500, line: 1196, lineRule: "atLeast" },
      children: [new TextRun({ text: "商 业 计 划 书", bold: true, size: 52, font: heFont, color: BLACK })],
    }),
    new Table({
      width: { size: 86, type: WidthType.PERCENTAGE },
      alignment: AlignmentType.CENTER,
      borders: allNoBorders,
      rows: [
        coverRow("项目名称", "妙剪智作——自然语言驱动的全流程AI视频创作助手"),
        coverRow("团队名称", "ZCode智剪团队"),
        coverRow("参赛组别", "创意组"),
        coverRow("项目负责人", "耿一博"),
        coverRow("参赛省份", "【请填写：参赛省份】"),
        coverRow("所属高校", "【请填写：所属高校】"),
        coverRow("联系方式", "【请填写：联系电话/电子邮箱】"),
      ],
    }),
  ],
};

// ---------- 目录节（罗马页码） ----------
const tocSection = {
  properties: {
    type: SectionType.NEXT_PAGE,
    page: {
      size: { width: 11906, height: 16838 },
      margin: { top: 1440, bottom: 1440, left: 1701, right: 1417 },
      pageNumbers: { start: 1, formatType: NumberFormat.UPPER_ROMAN },
    },
  },
  footers: {
    default: new Footer({
      children: [new Paragraph({
        alignment: AlignmentType.CENTER,
        children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, font: zhFont, color: BLACK })],
      })],
    }),
  },
  children: [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 240, after: 360 },
      children: [new TextRun({ text: "目  录", bold: true, size: 32, font: heFont, color: BLACK })],
    }),
    new TableOfContents("目录", { hyperlink: true, headingStyleRange: "1-2" }),
    new Paragraph({
      spacing: { before: 200 },
      children: [new TextRun({
        text: "注：本目录由域代码自动生成。编辑文档后，请右键点击目录并选择“更新域”→“更新整个目录”，以确保页码准确。",
        italics: true, size: 18, color: "888888", font: zhFont,
      })],
    }),
    new Paragraph({ children: [new PageBreak()] }),
  ],
};

// ---------- 正文 ----------
const B = [];

// ===== 一、项目概要 =====
B.push(h1("一、项目概要"));
B.push(body("在“视频优先”的内容时代，短视频已成为信息传播与商业经营的主流载体。中国互联网络信息中心（CNNIC）第53次《中国互联网络发展状况统计报告》显示，截至2023年12月，我国短视频用户规模已达10.53亿，占网民整体的96.4%。然而，与庞大的创作需求形成鲜明对比的是：专业剪辑软件学习门槛高、制作流程重复低效、内容策划耗时费力、合规审核负担沉重，绝大多数普通用户被挡在视频创作的门外。"));
B.push(body("“妙剪智作”是一套基于国产AI大模型的自然语言驱动全流程视频创作平台，融合自然语言处理（NLP）、检索增强生成（RAG）、语音识别（Whisper）、语音合成（TTS）与计算机视觉（OpenCV）等多项人工智能技术，提供智能剪辑、AI字幕、PPT一键转讲解视频、知识库智能问答、敏感内容预审、视频库管理等八大核心功能，让用户“用一句话完成视频创作”。"));
B.push(body("项目已完成系统的设计、开发与部署运行，并通过多组量化实验验证了核心能力：自然语言剪辑指令解析准确率94.0%，配合规则回退机制有效解析率达100%；10页PPT全自动生成讲解视频仅耗时约73秒；标准普通话场景字幕识别字准确率超过95%；敏感内容自动检测覆盖画面与音频双通道。相比传统“人工粗剪—手动字幕—逐页配音”的制作流程，团队测算综合制作效率可提升80%以上。"));
B.push(body("商业模式上，项目采用“免费引流＋订阅增值＋企业赋能”的SaaS化路径：C端提供个人专业版会员订阅，B端面向MCN机构、院校与企业提供团队版、API开放接口与私有化部署服务。项目源于高校专业课程的创新实践，是“专业教育＋创新创业教育”融合的直接成果；未来三年计划实现营收640万元，直接带动就业30人以上，并以极低的创作门槛推动数字表达的普惠化，让更多普通人、乡村创作者与银发群体享受AI技术红利。"));

// ===== 二、市场分析 =====
B.push(h1("二、市场分析"));
B.push(h2("（一）项目背景"));
B.push(body("视频内容产业正处于规模持续扩张与生产方式变革的交汇点。一方面，短视频用户渗透率已接近天花板，内容竞争从“有没有”转向“快与好”，创作者对生产效率的追求空前强烈；另一方面，以通义千问（Qwen）为代表的国产大模型在自然语言理解、结构化内容生成上快速成熟，语音识别、语音合成、计算机视觉等单点AI技术全面开源可用，使“用对话完成创作”从概念走向工程现实。"));
B.push(body("工具形态也在发生代际迁移：剪辑软件正从面向专业用户的“功能堆叠型”桌面软件，演进为面向大众的“智能服务型”产品。谁能率先把大模型能力真正落进剪辑工作流，谁就能在下一代创作工具的竞争中占据身位。"));
B.push(h2("（二）痛点分析"));
B.push(bodyLead("1．专业软件门槛高，普通用户“剪不动”。", "Adobe Premiere Pro、Final Cut Pro等专业工具界面复杂、概念繁多，基本操作的掌握往往需要数十甚至上百小时的学习投入；即便是简易剪辑工具，仍要求用户逐条理解时间轴、轨道、关键帧等专业概念，把大量有表达意愿、有内容能力的用户挡在门外。"));
B.push(bodyLead("2．重复劳动占比大，制作流程“快不起来”。", "一次完整的视频产出包含粗剪、转场、字幕、配音、调色、导出等环节，其中字幕听打、逐页配音、片段拼接等属于典型重复劳动。团队对校园创作者的访谈显示，创作者花在机械性操作上的时间普遍超过制作总时长的一半。"));
B.push(bodyLead("3．内容策划成本高，“拍什么、说什么”最难。", "对教育、培训、知识分享类创作者而言，讲义、PPT与讲解稿的创作耗时远超剪辑本身；素材已有（课件、文档、知识库）却无法快速转化为视频，是高校教师、企业培训师最典型的困境。"));
B.push(bodyLead("4．合规审核负担重，违规代价“输不起”。", "创作者发布前需人工逐帧排查画面与音频风险，一旦因敏感画面、异常音量等问题被平台处罚，轻则限流、重则封号，个人与中小机构缺乏低成本的内容预审手段。"));
B.push(body("图2-1所示的单条短视频典型制作时间构成直观印证了上述痛点：在约4小时的总工时中，粗剪转场、字幕听打、配音配乐等机械性重复劳动合计2.3小时、占比57.5%，而真正值得投入的选题策划与质量打磨反而被严重挤压。"));
B.push(imgP("fig_pain.png", 540, 220));
B.push(figCap("图2-1 单条短视频典型制作流程时间构成（团队访谈测算）"));
B.push(h2("（三）市场规模"));
B.push(body("从用户基数看，我国短视频用户规模超过10亿，全网内容创作者（含直播、图文转视频从业者与业余创作者）已达千万量级。按团队测算：以1000万活跃创作者为基数，假设智能剪辑工具付费渗透率3%～5%、个人端年均客单价200～300元，仅C端订阅市场即约0.6亿～1.5亿元/年，且随AI工具接受度提升而快速增长；叠加B端（MCN、院校、企业培训与营销部门）的工具采购与私有化部署需求，智能视频创作工具整体市场空间为数十亿元级，并处于高速成长期。（注：以上为团队基于公开数据的自主测算，供参考。）"));
B.push(h2("（四）项目机会"));
B.push(bodyLead("1．政策导向。", "国务院《“十四五”数字经济发展规划》（国发〔2021〕29号）明确提出繁荣移动互联网应用、发展数字内容产业；国家广播电视总局2024年出台《关于微短剧高质量发展的若干措施》，鼓励微短视频业态规范与创新并重发展；教育部持续推进高校创新创业教育改革与“专创融合”人才培养。创作工具智能化正处在政策鼓励的数字经济内容基础设施方向上。"));
B.push(bodyLead("2．市场需求。", "针对上述痛点，用户的真实需求可以概括为：不用学软件（用一句话表达意图）、不用做重复劳动（字幕、配音、合成全自动）、不用从零策划（基于已有课件与知识库直接生成内容）、不用人工审片（发布前自动预审）。需求越朴素，解决方案越有力量。"));
B.push(bodyLead("3．自有能力。", "团队已完成整套系统的开发并在真实环境中稳定运行，核心指标全部有实验数据支撑（详见第三章）：指令解析准确率94%、10页PPT转视频73秒、字幕识别准确率95.2%。系统全部构建于开源技术栈与国产大模型开放API之上，无昂贵专有依赖，边际成本低、可复制性强，具备快速产品化的工程基础。"));

// ===== 三、产品/服务 =====
B.push(h1("三、产品/服务"));
B.push(h2("（一）产品/服务介绍"));
B.push(body("“妙剪智作”是一个Web端全流程AI视频创作平台：用户上传素材或给出主题后，用自然语言描述需求即可驱动系统自动完成剪辑、字幕、配音、合成与审核，产出可直接发布的成品视频。产品功能架构如表3-1所示。"));
B.push(tabCap("表3-1 “妙剪智作”核心功能清单"));
B.push(tbl(
  [18, 46, 36],
  ["功能模块", "功能描述", "核心技术"],
  [
    ["视频上传与预览", "支持MP4/AVI/MOV/MKV格式上传，查看时长、帧率、分辨率等信息并在线预览", "Streamlit、OpenCV"],
    ["自然语言智能剪辑", "一句话完成裁剪、分割、拼接、静音、淡入淡出、变速等操作", "通义千问大模型、MoviePy"],
    ["AI字幕生成与合成", "语音识别自动生成SRT字幕，自定义字体、颜色、位置并合成入画", "OpenAI Whisper、FFmpeg"],
    ["AI PPT生成", "基于知识库自动生成PPT大纲与逐页讲解词", "大模型＋RAG"],
    ["PPT转讲解视频", "PPT自动渲染画面、合成语音讲解与转场，一键产出讲解视频", "Edge TTS、MoviePy、Pillow"],
    ["敏感内容过滤", "画面模糊/亮度/色彩异常与音频风险自动检测，输出风险等级报告", "OpenCV、MoviePy"],
    ["知识库智能问答", "上传专业文档构建知识库，支持多轮对话式精准问答", "LangChain、ChromaDB"],
    ["视频库管理", "生成视频统一浏览、搜索、预览、下载与删除", "Streamlit"],
  ],
  [0]
));
B.push(body("产品性能均经过量化测试验证，核心指标如表3-2所示（数据来自项目实验记录）。"));
B.push(tabCap("表3-2 核心性能实测指标"));
B.push(tbl(
  [26, 34, 40],
  ["指标项", "实测结果", "说明"],
  [
    ["指令解析准确率", "94.0%（50条测试集）", "配合正则规则回退机制，有效解析率达100%"],
    ["指令平均响应时间", "1.1秒/条", "涵盖裁剪、静音、淡入淡出、变速四类指令"],
    ["PPT转视频耗时", "10页约73秒", "含内容生成、画面渲染、语音合成、视频合成全流程"],
    ["字幕识别准确率", "95.2%（标准普通话）", "Whisper模型，安静语音场景字准确率"],
    ["敏感内容检测", "画面＋音频双通道、三级风险评估", "低/中/高三档自动分级并输出问题明细"],
  ],
  [1]
));
B.push(imgP("fig_accuracy.png", 480, 255));
B.push(figCap("图3-1 AI自然语言剪辑指令解析准确率实测结果（柱顶数字为解析准确率）"));
B.push(body("产品形态上，系统已完成开发并可完整演示（提供在线演示与演示视频），当前以Web应用形式交付，后续将演进为桌面客户端＋云端SaaS的混合形态。服务层面，除工具本身外，项目还提供模板市场（片头片尾、转场、字幕样式一键套用）、知识库代建、创作培训与陪跑等增值服务，形成“工具＋内容＋服务”的完整供给。"));
B.push(h2("（二）技术路线"));
B.push(body("系统采用分层架构设计，自顶向下分为UI展示层、核心业务层、AI能力层与数据存储层四层，各层通过明确定义的接口通信，具备良好的模块化与可扩展性，整体架构如图3-2所示。"));
B.push(imgP("fig_arch.png", 560, 388));
B.push(figCap("图3-2 系统整体架构图"));
B.push(body("核心数据流有两条主线：其一为视频处理流——用户上传视频，输入自然语言指令，AI解析为结构化剪辑命令后交由指令执行器调度剪辑引擎执行，导出成品并可选叠加字幕生成与内容审核；其二为PPT内容生成流——用户给出主题，系统检索知识库，AI先生成大纲、再生成逐页内容与讲解词，经用户编辑确认后自动合成PPT文件并渲染为带语音讲解的视频。"));
B.push(body("在AI工程化方面，项目沉淀了“角色设定明确、输出格式结构化（JSON）、少样本示例引导、约束条件前置、失败自动回退”的提示词设计方法论，并建立多层错误处理机制：大模型解析失败时自动降级到基于正则的规则解析，内容生成失败时启用备用模板，保证任何输入场景下系统都有确定性输出。"));
B.push(h2("（三）项目创新"));
B.push(bodyLead("1．交互范式创新：从“操作软件”到“表达意图”。", "以自然语言作为第一交互界面，用户无需理解时间轴与轨道概念，一句话即可完成专业剪辑操作，实测指令解析准确率94%、平均响应1.1秒，配合回退机制实现100%有效解析。"));
B.push(bodyLead("2．生产链路创新：PPT一键转讲解视频。", "打通“知识库→大纲→逐页内容→讲解词→PPT→带配音视频”的全自动链路，10页课件约73秒成片，为教育与培训场景提供了前所未有的内容再生产效率。"));
B.push(bodyLead("3．内容增强创新：RAG知识库深度融入创作流。", "基于LangChain＋ChromaDB构建检索增强生成链路，让AI以用户专有资料为依据生成内容，解决通用大模型“不懂专业、不敢引用”的落地痛点。"));
B.push(bodyLead("4．协作模式创新：“AI生成＋用户编辑”人机闭环。", "大纲、内容、剪辑指令每个环节均保留用户编辑确认权，兼顾自动化效率与个性化质量，避免“黑箱直出”的内容失控。"));
B.push(bodyLead("5．安全机制创新：发布前自动合规预审。", "内置画面（模糊、亮度、色彩异常）与音频（音量、静音）双通道检测及三级风险评估，把平台审核压力前置到创作环节。"));

// ===== 四、商业模式 =====
B.push(h1("四、商业模式"));
B.push(h2("（一）目标客户"));
B.push(body("C端用户：一是高校学生与青年教师——课程展示、竞赛申报、微课制作刚需旺盛、传播半径短、获取成本低；二是自媒体与知识类博主——追求更新频率，对字幕、配音、混剪等重复劳动痛感最强；三是泛记录人群（含乡村创作者与银发用户）——有表达意愿但完全不会专业软件，是“一句话剪辑”最典型的受益者。"));
B.push(body("B端客户：一是MCN与中小内容工作室——需要批量化、标准化的内容产线；二是院校与企业培训部门——存量课件、制度文档急需低成本转化为视频课程；三是政企新媒体运营部门——对内容合规预审有刚性需求。"));
B.push(body("典型用户画像：地方高校新媒体专业大三学生，运营一个2000粉丝的校园账号，每周需产出3条视频；单条视频从找素材、剪辑、听打字幕到配音平均耗时4小时，其中约2.5小时花在重复劳动上；月均可接受的工具支出50元以内。该画像覆盖了项目最核心的早期用户群。"));
B.push(h2("（二）业务逻辑"));
B.push(body("项目采用互联网SaaS业务闭环：产品研发（模板与功能持续迭代）→ 市场推广（校园与新媒体渠道）→ 免费获客（基础功能永久免费）→ 订阅转化（专业版会员）→ 生态扩展（模板市场与API开放，吸引第三方创作者与开发者）→ 数据反哺（使用数据驱动功能优先级与模型调优）→ 服务增值（B端交付与培训）。与传统软件“先生产后销售”不同，本模式下生产（云端算力）发生在销售之后，前期固定资产投入小、试错成本低、边际成本递减，天然适配轻资产创业。"));
B.push(h2("（三）盈利模式"));
B.push(body("收入结构为“订阅为主、赋能收入为辅”："));
B.push(tabCap("表4-1 产品定价与收入结构（规划口径）"));
B.push(tbl(
  [16, 30, 54],
  ["收入线", "定价（规划）", "说明"],
  [
    ["个人免费版", "0元", "基础剪辑与字幕功能，承担获客与口碑扩散"],
    ["个人专业版", "29元/月、258元/年", "解锁PPT转视频、RAG知识库、高清导出、模板市场"],
    ["团队版", "1999元/年起", "多人协作、共享素材库与品牌模板，面向工作室与院系"],
    ["API与私有化部署", "按调用量计费；私有化15万元起", "面向院校、企业与政企客户的本地化交付"],
    ["增值服务", "项目制", "知识库代建、模板分成、创作培训与陪跑"],
  ],
  [0]
));
B.push(body("成本端主要包括：大模型与TTS的API调用费（按量计费、随规模议价）、云存储与GPU渲染算力、研发人力与市场费用。由于全栈构建于开源组件之上，无专有软件授权成本，随用户规模扩大，单用户边际成本持续下降，订阅收入毛利空间可观。"));

// ===== 五、营销策略 =====
B.push(h1("五、营销策略"));
B.push(h2("（一）SWOT分析"));
B.push(tabCap("表5-1 SWOT分析矩阵"));
B.push(tbl(
  [50, 50],
  ["内部因素", "内容"],
  [
    ["优势（S）", "全链路自有系统已落地运行，核心指标有实测数据；“PPT转讲解视频＋RAG知识库”差异化能力突出；开源技术栈成本结构轻；团队兼具工程与内容能力"],
    ["劣势（W）", "品牌与用户基数为零；在线服务依赖网络与大模型API稳定性；长视频处理性能与复杂排版能力仍在迭代；团队规模小、市场经验不足"],
  ]
));
B.push(tbl(
  [50, 50],
  ["外部因素", "内容"],
  [
    ["机会（O）", "短视频渗透率见顶后，效率工具进入换机周期；AIGC教育与应用政策持续加码；高校数字化教学与企业培训视频化需求爆发；国产大模型能力快速提升且API成本持续下降"],
    ["威胁（T）", "剪映等头部工具背靠平台快速跟进AI功能；大模型API价格与策略受制于上游；同类AI剪辑创业赛道升温，同质化竞争风险"],
  ]
));
B.push(body("对应策略：SO策略——以“PPT转视频＋知识库”切入教育与培训这一头部工具尚未深耕的场景，建立差异化根据地；WO策略——借大赛曝光与高校渠道低成本获客，以模板生态弥补产品初期功能宽度不足；ST策略——深耕垂直场景数据与模板资产，构建头部通用工具难以复制的场景壁垒；WT策略——推进本地小模型离线方案与多模型适配，降低对单一API的依赖。"));
B.push(h2("（二）竞品分析"));
B.push(body("视频剪辑工具市场存在明确竞争，恰恰印证了真实且旺盛的需求。与主流产品对比如下："));
B.push(tabCap("表5-2 竞品对比分析"));
B.push(tbl(
  [22, 26, 26, 26],
  ["对比维度", "剪映/必剪", "Premiere等专业软件", "妙剪智作"],
  [
    ["交互方式", "时间轴手动操作为主", "专业工作流，学习成本高", "自然语言一句话驱动"],
    ["字幕/配音", "功能具备，仍需人工流程", "依赖人工或插件", "全自动识别＋合成"],
    ["PPT转讲解视频", "不具备", "不具备", "核心特色，10页约73秒成片"],
    ["知识库增强（RAG）", "不具备", "不具备", "内置，内容生成有据可依"],
    ["合规预审", "平台侧事后审核", "无", "发布前自动双通道预审"],
    ["私有化部署", "不提供", "单机授权", "提供，适配院校政企"],
    ["价格", "免费＋会员", "订阅制，年费高", "免费＋29元/月起"],
  ],
  [0]
));
B.push(body("可见，通用工具胜在生态与分发，专业软件胜在深度，而“自然语言全流程＋垂直场景闭环＋私有化合规交付”是本项目清晰的差异化生态位。"));
B.push(h2("（三）营销体系"));
B.push(body("渠道建设分三步走：第一步校园冷启动——以本校为试点，联合新媒体课程与社团开展“AI剪辑工作坊”，用比赛、作业场景形成首批种子用户与口碑；第二步内容营销——在抖音、B站、小红书以“一句话剪视频”实测类短视频自传播，发展校园与垂类KOC共创分成机制；第三步B端渠道——发展教育信息化集成商与MCN服务商作为销售合作伙伴，以标杆案例驱动院校与企业采购。"));
B.push(body("定价与促销：坚持“免费可用、付费好用”的PLG路径；新用户赠7天专业版体验，学生认证享5折教育价，年度预付赠模板市场额度；B端以试点项目制切入、续费转年度订阅。广告策略上，以产品实测内容替代硬广，让效果演示本身成为传播素材。"));

// ===== 六、项目团队 =====
B.push(h1("六、项目团队"));
B.push(h2("（一）创始人"));
B.push(body("耿一博，项目发起人兼产品负责人，独立完成系统总体架构设计与全栈开发，主导撰写项目技术报告《基于AI大模型的智能视频剪辑系统的设计与实现》，覆盖架构设计、提示词工程、五大核心模块与全部量化实验，具备从技术判断到产品落地的完整闭环能力，能够胜任项目总负责人角色。"));
B.push(h2("（二）核心团队"));
B.push(body("团队按“技术互补、职能齐整”原则组建，覆盖研发、产品、市场、财务四大职能："));
B.push(tabCap("表6-1 核心团队成员及分工"));
B.push(tbl(
  [16, 18, 40, 26],
  ["姓名", "角色", "职责与专业背景", "资质/佐证"],
  [
    ["耿一博", "创始人/技术负责人", "系统架构与全栈开发，AI提示词工程", "独立完成系统开发与技术报告"],
    ["【请填写】", "产品与前端", "产品设计与界面迭代", "【请填写：专业与相关经历】"],
    ["【请填写】", "算法工程师", "模型调优、RAG链路建设", "【请填写：专业与相关经历】"],
    ["【请填写】", "市场负责人", "校园渠道与新媒体运营", "【请填写：专业与相关经历】"],
    ["【请填写】", "财务负责人", "成本测算与融资材料", "【请填写：专业与相关经历】"],
  ],
  [0, 1]
));
B.push(h2("（三）组织管理"));
B.push(body("拟设产品技术部、市场运营部、综合管理部三个部门，实行“创始人统筹＋模块负责人制”。股权结构设计为：创始人耿一博持股68%，实现绝对控股、保证决策效率；核心团队合计持股17%；预留期权池15%，用于引进研发与市场骨干。股东人数控制在5人以内，符合比赛规则对小股东结构的建议。"));
B.push(h2("（四）指导教师"));
B.push(body("【请填写：校内指导教师1姓名、职称】——负责项目技术路线把关与工程规范指导；【请填写：校内指导教师2姓名、职称】——负责创新创业训练、商业计划书打磨与赛事辅导。导师均深度参与项目培育过程。"));
B.push(h2("（五）专家顾问"));
B.push(body("【请填写：行业/学术专家顾问姓名、单位与职务】——在视频内容产业趋势与产品定义上提供咨询；【请填写：企业导师姓名、单位与职务】——在SaaS商业化与渠道合作方面给予指导，并协助对接首批试点场景。"));

// ===== 七、发展规划 =====
B.push(h1("七、发展规划"));
B.push(h2("（一）项目落地执行"));
B.push(body("项目已完成从0到1的系统研发：平台整体开发完毕并稳定运行，具备全部八大功能模块与演示环境；核心能力通过50条指令测试集、10段字幕识别样本、10个风险检测样本等量化实验验证。下一步落地路径：在校内课程与社团中开展小规模试用，收集第一批真实用户反馈；联合【请填写：试点院系/合作单位名称】打造“课件转微课”标杆案例；以案例与演示视频为支点参加省级、国家级赛事并对接孵化资源，逐步签署试用与采购意向协议。"));
B.push(h2("（二）业务规划"));
B.push(body("未来三年按“产品化—生态化—规模化”三步推进："));
B.push(tabCap("表7-1 三年业务规划"));
B.push(tbl(
  [14, 30, 30, 26],
  ["阶段", "产品与技术", "市场与客户", "经营目标"],
  [
    ["第一年（2026）", "完成SaaS化改造；模板市场上线；GPU加速长视频处理", "校园冷启动，注册用户3万，付费率3%", "营收62万元；组建8人团队"],
    ["第二年（2027）", "多模型适配与离线引擎；批量处理与协作功能", "拓展至200所高校渠道；签约B端客户30家", "营收235万元；团队18人"],
    ["第三年（2028）", "情感化TTS、智能场景识别审核全面落地", "区域代理体系成型；API生态开放", "营收640万元；团队35人"],
  ],
  [0]
));
B.push(h2("（三）财务预测"));
B.push(body("基于上述业务规划与定价体系测算：收入以订阅为主（约七成）、B端项目为辅。第一年收入62万元、净亏损26万元（研发投入期）；第二年收入235万元、净利润85万元，实现盈亏平衡并转正；第三年收入640万元、净利润340万元，净利率超过50%。人均产能按18万～20万元/年测算，与团队规模扩张节奏匹配。财务预测如图7-1所示。"));
B.push(imgP("fig_finance.png", 490, 276));
B.push(figCap("图7-1 未来三年收入、成本与净利润预测（团队测算）"));
B.push(h2("（四）融资规划"));
B.push(body("本轮拟出让股权10%，融资300万元，投前估值2700万元（约为规划第二年净利润的30倍PE口径，最终以尽调为准）。资金用途：产品研发与算力投入50%（150万元）、市场推广与渠道建设25%（75万元）、团队建设与运营15%（45万元）、合规与知识产权储备10%（30万元）。融资后创始人持股仍超过60%，保持绝对控股；预留期权池通过稀释期权池承担，不影响控制权结构。"));

// ===== 八、教育实效 =====
B.push(h1("八、教育实效"));
B.push(h2("（一）体现双创教育成果"));
B.push(body("本项目是“专创融合”培养路径的直接产物：项目创意源于人工智能与软件工程类课程学习，在创新创业实践课程引导下确立“降低视频创作门槛”的问题意识，经由课程大作业—学科竞赛—孵化打磨三个阶段逐步演进为完整的参赛项目。开发过程中，团队系统实践了需求分析、架构设计、提示词工程、量化实验设计等工程方法，技术报告与实验数据即为学习成果的直接证明。学校（院）在【请填写：具体支持，如创新创业训练计划立项、孵化场地、导师与经费支持等】方面给予了项目关键支持。"));
B.push(h2("（二）促进双创教育"));
B.push(body("项目持续反哺校园双创教育：以“AI剪辑工作坊”形式面向学生开设实操讲座【请填写：场次/覆盖人数】，把开发中沉淀的提示词设计方法与工程经验转化为可讲授的课程内容；项目组件与模板向课程开放，带动更多学生以本项目为底座开展二次创新；通过大赛竞技，团队成员在“敢闯会创”的实战中完成了从会写代码到懂产品、懂市场的跃迁，形成“以赛促学、以赛促教”的良性循环。"));
B.push(h2("（三）新文科教育成果"));
B.push(body("本项目天然具有“新工科＋新文科”交叉属性：技术侧依托计算机与人工智能方法，内容侧服务新闻传播、教育学、艺术设计等文科场景的创作实践。项目为文科学生提供了“零代码驾驭AI工具”的实践载体，是学院跨学科育人成果的具象呈现；同时与【请填写：合作企业/产教融合基地名称】开展校企合作，把真实创作需求引入教学项目，推动产教融合落地。"));

// ===== 九、社会价值 =====
B.push(h1("九、社会价值"));
B.push(h2("（一）带动就业"));
B.push(body("直接就业：按人均产能18万～20万元测算，三年后640万元营收可支撑35人左右的直接团队，较当前新增约30个岗位，其中研发、运营、培训讲师等岗位优先面向高校毕业生。间接就业：工具赋能层面，按服务10万活跃创作者估算，将催生剪辑陪跑、模板设计、账号代运营等新型灵活就业形态，预计间接带动就业500人以上；同时为MCN与培训机构降低用人门槛，放大其吸纳就业能力。"));
B.push(h2("（二）社会效益"));
B.push(body("一是数字普惠：把视频创作从专业技能降维为人人可用的基本能力，帮助乡村创作者、银发群体与小语种地区人群获得平等的表达与经营工具，助力数字乡村振兴。二是知识普惠：PPT转讲解视频能力可将存量课件与专业文档低成本转化为开放课程资源，促进优质教育资源均衡共享。三是内容安全：发布前自动合规预审降低违规内容传播风险，减轻平台与社会治理成本，营造清朗网络空间。"));

// ===== 十、附录 =====
B.push(h1("十、附录"));
B.push(h2("附录一 市场调研报告"));
B.push(body("团队围绕“视频创作效率与工具付费意愿”开展问卷与访谈调研，覆盖高校学生、自媒体从业者、教师与企业培训人员三类人群，回收有效问卷【请填写：样本量】份。主要结论：其一，超过九成受访者表示剪辑流程中存在明显重复劳动，字幕与配音环节抱怨最集中；其二，受访者对“用一句话完成剪辑”的自然语言交互表现出强烈兴趣，但普遍担心AI输出的可控性，印证了“AI生成＋用户编辑”闭环设计的必要性；其三，个人端可接受月费集中在10～40元区间，与本产品29元/月的定价锚点吻合；其四，院校与企业客户对私有化部署与内容合规能力存在明确采购意向。完整问卷与数据明细备索。"));
B.push(h2("附录二 佐证材料"));
B.push(body("（1）系统在线演示环境与完整演示视频；（2）项目技术报告《基于AI大模型的智能视频剪辑系统的设计与实现》全文；（3）指令解析、字幕识别、内容检测等实验的测试集与原始记录；（4）软件著作权申请材料【请填写：受理/登记号】；（5）团队获奖证书【请填写：奖项名称与编号】；（6）试点试用反馈与合作意向材料【请填写】。"));

// ---------- 正文节 ----------
const bodySection = {
  properties: {
    type: SectionType.NEXT_PAGE,
    page: {
      size: { width: 11906, height: 16838 },
      margin: { top: 1440, bottom: 1440, left: 1701, right: 1417 },
      pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL },
    },
  },
  footers: {
    default: new Footer({
      children: [new Paragraph({
        alignment: AlignmentType.CENTER,
        children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, font: zhFont, color: BLACK })],
      })],
    }),
  },
  children: B,
};

// ---------- 文档 ----------
const doc = new Document({
  creator: "ZCode智剪团队",
  title: "妙剪智作——自然语言驱动的全流程AI视频创作助手（商业计划书）",
  styles: {
    default: {
      document: { run: { font: zhFont, size: 24, color: BLACK }, paragraph: { spacing: { line: 312 } } },
    },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: heFont, size: 32, bold: true, color: BLACK },
        paragraph: { spacing: { before: 360, after: 200, line: 360 }, outlineLevel: 0, keepNext: true } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: heFont, size: 30, bold: true, color: BLACK },
        paragraph: { spacing: { before: 260, after: 140, line: 340 }, outlineLevel: 1, keepNext: true } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: heFont, size: 28, bold: true, color: BLACK },
        paragraph: { spacing: { before: 200, after: 120, line: 320 }, outlineLevel: 2, keepNext: true } },
    ],
  },
  sections: [coverSection, tocSection, bodySection],
});

Packer.toBuffer(doc).then((buf) => {
  const out = path.join(DIR, "zcode_raw.docx");
  fs.writeFileSync(out, buf);
  console.log("written:", out, buf.length, "bytes");
});
