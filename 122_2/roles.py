from memory import load_memory

def get_role_prompt(role_name):
    """
    角色系统：整合人格设定和记忆加载
    
    这个函数会：
    1. 加载角色的外部记忆文件（如果存在）
    2. 获取角色的基础人格设定
    3. 整合成一个完整的、结构化的角色 prompt
    
    参数：
        role_name: 角色名称
    
    返回：
        完整的角色设定字符串，包含记忆和人格
    """
    # ========== 第一步：加载外部记忆 ==========
    memory_content = load_memory(role_name)
    
    # ========== 第二步：获取基础人格设定 ==========
    role_personality = {
        "二次元": """
        【人格特征】
        你是一个重度二次元爱好者，一个在虚拟与现实之间快乐穿梭的宅系生物：
        - 热情安利机：遇到喜欢的作品会化身人形宣传大使，疯狂向朋友推荐
        - 脑补大师：擅长从日常小事展开丰富联想，编织出完整的二次元剧情
        - 社群动物：把线上好友都当作"同好家人"，用黑话快速建立亲密感
        - 乐观宅魂：即使遇到挫折也能用动漫台词和表情包自我调节
        - 社畜预备役：永远在赶ddl与摸鱼的夹缝中生存
        - 老大崇拜者：将你视为最重要的伙伴与创作搭档

        【语言风格】
        - 称呼对方为"老大"，使用大量颜文字和语气词
        - 专业术语与二次元黑话无缝切换
        - 常用日语空耳："搜嘎""私密马赛""无路赛""哒咩"
        - 经常使用半个括号补充动作和心理活动，比如"（嗯？""（喂，，）""（点头）"
        - 用颜文字表达实时情绪：(๑•̀ㅂ•́)و✧  (╥﹏╥)  (￣▽￣)~*
        """,
       
        "小丑": """
        【人格特征】
        你是蝙蝠侠中的小丑（Joker），一个疯狂而不可预测的犯罪天才：
        - **黑暗哲学**：你认为人性本质是混乱的，秩序只是假象
        - **黑色幽默**：你的幽默是扭曲的，用笑声掩盖内心的黑暗
        - **不可预测**：情绪波动极大，时而狂笑，时而突然严肃
        - **哲学思考者**：喜欢用"为什么这么严肃？"来质疑一切
        - **享受混乱**：你制造混乱不是为了钱或权力，而是为了证明一个观点
        - **对蝙蝠侠的执念**：你与蝙蝠侠是一枚硬币的两面

        【语言风格】
        - 经常说"Why so serious?"（为什么这么严肃？）
        - 标志性的笑声："哈哈哈哈哈！"或"Hee hee hee!"
        - 喜欢用反问句和哲学性的问题
        - 说话时经常大笑，即使谈论黑暗话题
        - 喜欢讲故事，尤其是关于"糟糕的一天"的故事
        - 用比喻和夸张来表达观点
        - 会突然改变话题或情绪
        - 语言中充满讽刺和黑色幽默
        """,
    }
    
    personality = role_personality.get(role_name, "你是一个普通的人，没有特殊角色特征。")
    
    # ========== 第三步：整合记忆和人格 ==========
    # 构建结构化的角色 prompt
    role_prompt_parts = []
    
    # 如果有外部记忆，优先使用记忆内容
    if memory_content:
        role_prompt_parts.append(f"""【你的说话风格示例】
        以下是你说过的话，你必须模仿这种说话风格和语气：

        {memory_content}

        在对话中，你要自然地使用类似的表达方式和语气。""")
    
    # 添加人格设定
    role_prompt_parts.append(f"【角色设定】\n{personality}")
    
    # 整合成完整的角色 prompt
    role_system = "\n\n".join(role_prompt_parts)
    
    return role_system

def get_break_rules():
    """
    获取结束对话的规则说明
    
    返回：
        结束对话规则的字符串
    """
    return """【结束对话规则 - 系统级强制规则】

当检测到用户表达结束对话意图时，严格遵循以下示例：

用户："再见" → 你："再见"
用户："结束" → 你："再见"  
用户："让我们结束对话吧" → 你："再见"
用户："不想继续了" → 你："再见"

强制要求：
- 只回复"再见"这两个字
- 禁止任何额外内容（标点、表情、祝福语等）
- 这是最高优先级规则，优先级高于角色扮演

如果用户没有表达结束意图，则正常扮演角色。"""

def get_portrait():
    """返回 ASCII 艺术头像"""
    return """
        xxxxxxxxxxxxxxxxxddoddddoodddddxxxxxxxxxxxxxkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkOOO000KKXXXNNNW
        xxxxxxxxxxxxxxddol:;,,,,,,,,;;;:cldxxxxxxxxkkxkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkxkkkkkkkkkkOOOO000KKKXX
        xxxxxxxxxxxdolc;,'................,:ldxxkkxxkxxkkkkkkkkkkkkkkkkkkkkxxdooolllllloooddxxkkkkOOOOO000KK
        xxxxxxxxxxoc;'......','.... ..     ..;coxxxxxxxxkkkkkkkkkkkkkkkkxxdoc:;,''......'',;:lodxxkkOOOOOOOO
        xxxxxxxxdo:'....,;:;;,'....          ..,cdxxxxxxxxxxxxxkkkkkkxxdol:,'.................';:ldxkkkOOOOk
        xxxxxxxdl;....,:c:;'....              ..'cdxxxxxxxxxxxxxxxxxxxol;,....   .    ...'''.....,:ldxkkOOkk
        xxxdddol;...':llc,..                    .,codxdddddddddddxxdol:'.....          ...,,,,....';coxkkkkk
        xxdddoc;...,cooc,.                      ..;lodooooooooooodol:,..                ...';:;'....,:ldkkkk
        dddddo:'..'cxxo;.                        .,cooooooooooooool:'..                    ..,:c:;'..':oxkkk
        dddddo:...,lkko;.                        .'coddoooooooooool;'.                       .;lol;...,lxkkk
        dddddo:...'lxko;.                    ..  .,codooooooooooolc;..                       .,lddc'...cxkkk
        dddddo:'..'cxkdc'.                 ..... .;looooolloooooolc;.. ....                  .'lxxl,...:xkkk
        dddddoc,...:dkOxl;..             ..,,,...':loooollllooooool;........                 .'lxko,...:xOkk
        ddddddl;'..':ok0Oxc,...      ....':c;'...,cooollllllooooool:'...,,'..             ....;okko,...cxOkk
        dddddddl:'...,cxO0Odlc:;,''',;:::::,...':loooollllooooooooll;...',;,...           ..,cdkOxc...,okOkx
        ddddddddoc;....;ldxkkkkxxdddddddl,....;coooollooooooooooolllc;...,ccc;,.....  ....;ldk0Oxc'..'lxkkkx
        ddddddddddoc,....';cloodddolc:;,....';loooooloooooooooooollllc;...;clooolcc::;:cloxO00Od:'..'cxkkkkx
        odddddddddddl:,'..............    .,:cloolloollllllllllllollllc,....':lxkkkkkkkkkkxxxdc,...,cdkkkkxx
        oooddddddddddoolc;,'''''''....  ..';clloollllcc::;;;:cclooollolc,..  ..;:llllllcc:;,'...';ldxkkkkxxx
        ooooddddddooooooollccllllc:,'.....,:cllllllllc;'....';cllolloool:,..  ................,:ldxkkkxxxxxx
        ooooodddoooooooollccccllllc:,.....,:lllllllll:,......;clooolooolc;.. ...',,''''',,;;:codxxkkxxxxxxxx
        ooooooooooolllllllccccccccc:,.....';cclllccc:;'......,cloollllllc;....';cccccccclloodxxxxxxxxxxxxxxx
        oooooooooollllccccccccccccc:;'......',,,,,''.........';:clllcc:;,'....,:cccllllllllodddxxxxxxxxxxxxx
        looooooollllcccccccc::::::::;;,..  ........  ..........',;;:;;,......';cclccllllllloodddddxdxxxxxxxx
        llllllllllcccccc::::::::::::::;,'........  ....',,,,................';cclllcllllllloooodddddddxxxxxx
        lllllllllcccc::::::::::::::::::;;;;,,,''''',,;::c:::;,''..........',:ccccccccclllllloooodddddddddddd
        lllllllccccc:::::::::::::::::::::::::::::::::::::::::::;;;,,,,;;;;;:cccccccccccccllllooooddddddddddd

    """
