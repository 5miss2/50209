from app import create_app, db
from app.models import User, Category, Question, Answer
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    print("=" * 50)
    print("初始化数据库并添加测试数据")
    print("=" * 50)
    
    db.create_all()
    print("\n[1/4] 检查数据库表... 完成")
    
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@fakao.com',
            password_hash=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)
        print("[2/4] 创建管理员账号... 完成 (admin/admin123)")
    else:
        print("[2/4] 管理员账号已存在... 跳过")
    
    categories_data = [
        {'name': '法理学', 'description': '法理学基础理论知识'},
        {'name': '宪法学', 'description': '宪法学相关知识'},
        {'name': '民法', 'description': '民事法律相关知识'},
        {'name': '刑法', 'description': '刑事法律相关知识'},
        {'name': '行政法', 'description': '行政法律相关知识'},
        {'name': '民事诉讼法', 'description': '民事诉讼程序相关知识'},
        {'name': '刑事诉讼法', 'description': '刑事诉讼程序相关知识'},
        {'name': '商经法', 'description': '商法和经济法相关知识'},
    ]
    
    category_map = {}
    for cat_data in categories_data:
        cat = Category.query.filter_by(name=cat_data['name']).first()
        if not cat:
            cat = Category(name=cat_data['name'], description=cat_data['description'])
            db.session.add(cat)
            db.session.flush()
            print(f"[3/4] 创建分类: {cat_data['name']}... 完成")
        else:
            print(f"[3/4] 分类已存在: {cat_data['name']}... 跳过")
        category_map[cat_data['name']] = cat.id
    
    db.session.commit()
    
    sample_questions = [
        {
            "category": "法理学",
            "content": "下列关于法的本质的表述中，正确的是？",
            "question_type": "single",
            "difficulty": 1,
            "explanation": "法的本质是统治阶级意志的体现，这是马克思主义法学的核心观点。法是由国家制定或认可并由国家强制力保证实施的，反映统治阶级意志的规范体系。",
            "answers": [
                {"label": "A", "content": "法是神的意志的体现", "is_correct": False},
                {"label": "B", "content": "法是统治阶级意志的体现", "is_correct": True},
                {"label": "C", "content": "法是公共意志的体现", "is_correct": False},
                {"label": "D", "content": "法是理性的体现", "is_correct": False}
            ]
        },
        {
            "category": "法理学",
            "content": "法的规范作用不包括下列哪一项？",
            "question_type": "single",
            "difficulty": 2,
            "explanation": "法的规范作用包括：指引作用、评价作用、预测作用、强制作用、教育作用。经济作用属于法的社会作用，不属于规范作用。",
            "answers": [
                {"label": "A", "content": "指引作用", "is_correct": False},
                {"label": "B", "content": "评价作用", "is_correct": False},
                {"label": "C", "content": "经济作用", "is_correct": True},
                {"label": "D", "content": "预测作用", "is_correct": False}
            ]
        },
        {
            "category": "法理学",
            "content": "下列关于法律责任的表述，错误的是？",
            "question_type": "single",
            "difficulty": 2,
            "explanation": "法律责任是指行为人由于违法行为、违约行为或者由于法律规定而应承受的某种不利的法律后果。法律责任具有国家强制性，但不是所有法律责任都必须由国家强制力直接干预，民事责任可以由当事人协商解决。",
            "answers": [
                {"label": "A", "content": "法律责任具有国家强制性", "is_correct": False},
                {"label": "B", "content": "法律责任只能由司法机关追究", "is_correct": True},
                {"label": "C", "content": "法律责任的目的在于保障法律上权利、义务得以实现", "is_correct": False},
                {"label": "D", "content": "法律责任是法律规范的组成部分", "is_correct": False}
            ]
        },
        {
            "category": "民法",
            "content": "根据《民法典》规定，限制民事行为能力人是指？",
            "question_type": "multiple",
            "difficulty": 2,
            "explanation": "根据《民法典》第19条和第22条规定，八周岁以上的未成年人为限制民事行为能力人；不能完全辨认自己行为的成年人为限制民事行为能力人。",
            "answers": [
                {"label": "A", "content": "八周岁以上的未成年人", "is_correct": True},
                {"label": "B", "content": "十六周岁以上不满十八周岁的公民，以自己的劳动收入为主要生活来源的", "is_correct": False},
                {"label": "C", "content": "不能完全辨认自己行为的成年人", "is_correct": True},
                {"label": "D", "content": "不满八周岁的未成年人", "is_correct": False}
            ]
        },
        {
            "category": "民法",
            "content": "下列哪些情形下，当事人可以解除合同？",
            "question_type": "multiple",
            "difficulty": 3,
            "explanation": "根据《民法典》第563条规定，有下列情形之一的，当事人可以解除合同：（一）因不可抗力致使不能实现合同目的；（二）在履行期限届满前，当事人一方明确表示或者以自己的行为表明不履行主要债务；（三）当事人一方迟延履行主要债务，经催告后在合理期限内仍未履行；（四）当事人一方迟延履行债务或者有其他违约行为致使不能实现合同目的；（五）法律规定的其他情形。",
            "answers": [
                {"label": "A", "content": "因不可抗力致使不能实现合同目的", "is_correct": True},
                {"label": "B", "content": "当事人一方迟延履行主要债务，经催告后在合理期限内仍未履行", "is_correct": True},
                {"label": "C", "content": "当事人一方有轻微违约行为", "is_correct": False},
                {"label": "D", "content": "在履行期限届满前，当事人一方明确表示不履行主要债务", "is_correct": True}
            ]
        },
        {
            "category": "民法",
            "content": "下列哪些属于无效的民事法律行为？",
            "question_type": "multiple",
            "difficulty": 2,
            "explanation": "根据《民法典》第144条、第146条、第153条、第154条规定，无效的民事法律行为包括：（1）无民事行为能力人实施的民事法律行为无效；（2）行为人与相对人以虚假的意思表示实施的民事法律行为无效；（3）违反法律、行政法规的强制性规定的民事法律行为无效，但是该强制性规定不导致该民事法律行为无效的除外；（4）违背公序良俗的民事法律行为无效；（5）行为人与相对人恶意串通，损害他人合法权益的民事法律行为无效。",
            "answers": [
                {"label": "A", "content": "无民事行为能力人实施的民事法律行为", "is_correct": True},
                {"label": "B", "content": "以虚假的意思表示实施的民事法律行为", "is_correct": True},
                {"label": "C", "content": "因重大误解实施的民事法律行为", "is_correct": False},
                {"label": "D", "content": "违背公序良俗的民事法律行为", "is_correct": True}
            ]
        },
        {
            "category": "刑法",
            "content": "我国刑法规定的基本原则不包括？",
            "question_type": "single",
            "difficulty": 1,
            "explanation": "我国刑法规定的三大基本原则是：罪刑法定原则、适用刑法人人平等原则、罪刑相适应原则。类推原则是被禁止的。",
            "answers": [
                {"label": "A", "content": "罪刑法定原则", "is_correct": False},
                {"label": "B", "content": "适用刑法人人平等原则", "is_correct": False},
                {"label": "C", "content": "类推原则", "is_correct": True},
                {"label": "D", "content": "罪刑相适应原则", "is_correct": False}
            ]
        },
        {
            "category": "刑法",
            "content": "下列关于正当防卫的表述，正确的是？",
            "question_type": "multiple",
            "difficulty": 3,
            "explanation": "根据《刑法》第20条规定，为了使国家、公共利益、本人或者他人的人身、财产和其他权利免受正在进行的不法侵害，而采取的制止不法侵害的行为，对不法侵害人造成损害的，属于正当防卫，不负刑事责任。正当防卫明显超过必要限度造成重大损害的，应当负刑事责任，但是应当减轻或者免除处罚。对正在进行行凶、杀人、抢劫、强奸、绑架以及其他严重危及人身安全的暴力犯罪，采取防卫行为，造成不法侵害人伤亡的，不属于防卫过当，不负刑事责任。",
            "answers": [
                {"label": "A", "content": "正当防卫必须针对正在进行的不法侵害", "is_correct": True},
                {"label": "B", "content": "正当防卫只能针对不法侵害人本人", "is_correct": True},
                {"label": "C", "content": "防卫过当应当负刑事责任，但可以从轻或减轻处罚", "is_correct": False},
                {"label": "D", "content": "对严重危及人身安全的暴力犯罪，无防卫限度限制", "is_correct": True}
            ]
        },
        {
            "category": "刑法",
            "content": "下列关于犯罪未遂的表述，正确的是？",
            "question_type": "single",
            "difficulty": 2,
            "explanation": "根据《刑法》第23条规定，已经着手实行犯罪，由于犯罪分子意志以外的原因而未得逞的，是犯罪未遂。对于未遂犯，可以比照既遂犯从轻或者减轻处罚。",
            "answers": [
                {"label": "A", "content": "犯罪未遂是指在犯罪预备阶段停止犯罪", "is_correct": False},
                {"label": "B", "content": "犯罪未遂是由于犯罪分子意志以内的原因未得逞", "is_correct": False},
                {"label": "C", "content": "对于未遂犯，可以比照既遂犯从轻或者减轻处罚", "is_correct": True},
                {"label": "D", "content": "犯罪未遂必须造成实际损害结果", "is_correct": False}
            ]
        },
        {
            "category": "宪法学",
            "content": "我国现行宪法是哪一年制定的？",
            "question_type": "single",
            "difficulty": 1,
            "explanation": "我国现行宪法是1982年12月4日由第五届全国人民代表大会第五次会议通过的，至今已进行了五次修正案（1988年、1993年、1999年、2004年、2018年）。",
            "answers": [
                {"label": "A", "content": "1954年", "is_correct": False},
                {"label": "B", "content": "1975年", "is_correct": False},
                {"label": "C", "content": "1978年", "is_correct": False},
                {"label": "D", "content": "1982年", "is_correct": True}
            ]
        },
        {
            "category": "宪法学",
            "content": "下列哪些属于公民的基本权利？",
            "question_type": "multiple",
            "difficulty": 2,
            "explanation": "根据我国宪法规定，公民的基本权利包括：平等权、政治权利和自由、宗教信仰自由、人身自由、社会经济权利、文化教育权利等。依法纳税是公民的基本义务，不是权利。",
            "answers": [
                {"label": "A", "content": "平等权", "is_correct": True},
                {"label": "B", "content": "宗教信仰自由", "is_correct": True},
                {"label": "C", "content": "依法纳税", "is_correct": False},
                {"label": "D", "content": "受教育权", "is_correct": True}
            ]
        },
        {
            "category": "行政法",
            "content": "行政复议的申请期限一般为？",
            "question_type": "single",
            "difficulty": 2,
            "explanation": "根据《行政复议法》第9条规定，公民、法人或者其他组织认为具体行政行为侵犯其合法权益的，可以自知道该具体行政行为之日起六十日内提出行政复议申请；但是法律规定的申请期限超过六十日的除外。",
            "answers": [
                {"label": "A", "content": "15日", "is_correct": False},
                {"label": "B", "content": "30日", "is_correct": False},
                {"label": "C", "content": "60日", "is_correct": True},
                {"label": "D", "content": "90日", "is_correct": False}
            ]
        },
        {
            "category": "行政法",
            "content": "下列哪些属于行政处罚的种类？",
            "question_type": "multiple",
            "difficulty": 2,
            "explanation": "根据《行政处罚法》第9条规定，行政处罚的种类包括：（一）警告、通报批评；（二）罚款、没收违法所得、没收非法财物；（三）暂扣许可证件、降低资质等级、吊销许可证件；（四）限制开展生产经营活动、责令停产停业、责令关闭、限制从业；（五）行政拘留；（六）法律、行政法规规定的其他行政处罚。罚金是刑罚种类，不是行政处罚。",
            "answers": [
                {"label": "A", "content": "警告", "is_correct": True},
                {"label": "B", "content": "罚款", "is_correct": True},
                {"label": "C", "content": "罚金", "is_correct": False},
                {"label": "D", "content": "行政拘留", "is_correct": True}
            ]
        },
        {
            "category": "民事诉讼法",
            "content": "民事诉讼中，简易程序的审理期限为？",
            "question_type": "single",
            "difficulty": 2,
            "explanation": "根据《民事诉讼法》第164条规定，人民法院适用简易程序审理案件，应当在立案之日起三个月内审结。有特殊情况需要延长的，经本院院长批准，可以延长一个月。",
            "answers": [
                {"label": "A", "content": "1个月", "is_correct": False},
                {"label": "B", "content": "3个月", "is_correct": True},
                {"label": "C", "content": "6个月", "is_correct": False},
                {"label": "D", "content": "12个月", "is_correct": False}
            ]
        },
        {
            "category": "民事诉讼法",
            "content": "下列关于民事诉讼管辖的表述，正确的是？",
            "question_type": "multiple",
            "difficulty": 3,
            "explanation": "根据《民事诉讼法》规定，对公民提起的民事诉讼，由被告住所地人民法院管辖；被告住所地与经常居住地不一致的，由经常居住地人民法院管辖。因不动产纠纷提起的诉讼，由不动产所在地人民法院管辖。因合同纠纷提起的诉讼，由被告住所地或者合同履行地人民法院管辖。",
            "answers": [
                {"label": "A", "content": "对公民提起的民事诉讼，由被告住所地人民法院管辖", "is_correct": True},
                {"label": "B", "content": "因不动产纠纷提起的诉讼，由不动产所在地人民法院管辖", "is_correct": True},
                {"label": "C", "content": "因合同纠纷提起的诉讼，只能由合同履行地人民法院管辖", "is_correct": False},
                {"label": "D", "content": "被告住所地与经常居住地不一致的，由经常居住地人民法院管辖", "is_correct": True}
            ]
        }
    ]
    
    questions_added = 0
    for q_data in sample_questions:
        category_id = category_map.get(q_data["category"])
        if not category_id:
            print(f"[4/4] 分类 '{q_data['category']}' 不存在，跳过")
            continue
        
        existing_question = Question.query.filter_by(
            content=q_data["content"],
            category_id=category_id
        ).first()
        
        if existing_question:
            print(f"[4/4] 题目已存在: {q_data['content'][:25]}... 跳过")
            continue
        
        question = Question(
            content=q_data["content"],
            question_type=q_data["question_type"],
            category_id=category_id,
            difficulty=q_data["difficulty"],
            explanation=q_data["explanation"]
        )
        db.session.add(question)
        db.session.flush()
        
        for ans_data in q_data["answers"]:
            answer = Answer(
                question_id=question.id,
                content=ans_data["content"],
                option_label=ans_data["label"],
                is_correct=ans_data["is_correct"]
            )
            db.session.add(answer)
        
        questions_added += 1
        print(f"[4/4] 添加题目: {q_data['category']} - {q_data['content'][:25]}...")
    
    db.session.commit()
    
    print("\n" + "=" * 50)
    print("初始化完成！")
    print("=" * 50)
    print(f"分类数量: {Category.query.count()}")
    print(f"题目数量: {Question.query.count()}")
    print(f"新增题目: {questions_added}")
    print("\n测试账号:")
    print("  - 管理员: admin / admin123")
    print("\n请重新启动Flask应用以使数据生效。")
