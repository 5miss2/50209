from app import create_app, db
from app.models import Category, Question, Answer

app = create_app()

with app.app_context():
    print("开始添加测试题目数据...")
    
    categories = Category.query.all()
    print(f"当前分类数量: {len(categories)}")
    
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
        }
    ]
    
    questions_added = 0
    for q_data in sample_questions:
        category = Category.query.filter_by(name=q_data["category"]).first()
        if not category:
            print(f"分类 '{q_data['category']}' 不存在，跳过")
            continue
        
        existing_question = Question.query.filter_by(
            content=q_data["content"],
            category_id=category.id
        ).first()
        
        if existing_question:
            print(f"题目已存在: {q_data['content'][:30]}...")
            continue
        
        question = Question(
            content=q_data["content"],
            question_type=q_data["question_type"],
            category_id=category.id,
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
        print(f"添加题目: {q_data['category']} - {q_data['content'][:30]}...")
    
    db.session.commit()
    print(f"\n完成！共添加 {questions_added} 道测试题目")
    
    total_questions = Question.query.count()
    print(f"题库总题目数: {total_questions}")
