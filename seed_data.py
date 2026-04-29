from app import create_app, db
from app.models import User, Sport, Registration, ScoringRule, Result, TeamStanding, Announcement, Message, Declaration
from datetime import datetime, timedelta

app = create_app()

def seed_database():
    with app.app_context():
        db.create_all()
        
        if ScoringRule.query.count() == 0:
            scoring_rules = [
                {'rank': 1, 'points': 10, 'is_record_bonus': False, 'category': None},
                {'rank': 2, 'points': 7, 'is_record_bonus': False, 'category': None},
                {'rank': 3, 'points': 5, 'is_record_bonus': False, 'category': None},
                {'rank': 4, 'points': 3, 'is_record_bonus': False, 'category': None},
                {'rank': 5, 'points': 2, 'is_record_bonus': False, 'category': None},
                {'rank': 6, 'points': 1, 'is_record_bonus': False, 'category': None},
                {'rank': 7, 'points': 0, 'is_record_bonus': False, 'category': None},
                {'rank': 8, 'points': 0, 'is_record_bonus': False, 'category': None},
                {'rank': 1, 'points': 5, 'is_record_bonus': True, 'category': None},
            ]
            
            for rule_data in scoring_rules:
                rule = ScoringRule(**rule_data)
                db.session.add(rule)
            
            db.session.commit()
            print('积分规则数据已创建')
        else:
            print('积分规则数据已存在')
        
        if User.query.count() == 0:
            coach1 = User(
                username='coach1',
                name='张教练',
                role='coach',
                unit='清华大学'
            )
            coach1.set_password('123456')
            
            coach2 = User(
                username='coach2',
                name='李教练',
                role='coach',
                unit='北京大学'
            )
            coach2.set_password('123456')
            
            athlete1 = User(
                username='athlete1',
                name='张三',
                role='athlete',
                unit='清华大学'
            )
            athlete1.set_password('123456')
            
            athlete2 = User(
                username='athlete2',
                name='李四',
                role='athlete',
                unit='清华大学'
            )
            athlete2.set_password('123456')
            
            athlete3 = User(
                username='athlete3',
                name='王五',
                role='athlete',
                unit='北京大学'
            )
            athlete3.set_password('123456')
            
            db.session.add_all([coach1, coach2, athlete1, athlete2, athlete3])
            db.session.commit()
            
            print('用户数据已创建')
            print('教练账号: coach1/123456 (清华大学)')
            print('教练账号: coach2/123456 (北京大学)')
            print('运动员账号: athlete1/123456 (张三-清华大学)')
            print('运动员账号: athlete2/123456 (李四-清华大学)')
            print('运动员账号: athlete3/123456 (王五-北京大学)')
        else:
            print('用户数据已存在')
        
        if Sport.query.count() == 0:
            sports_data = [
                {
                    'name': '100米短跑',
                    'category': '田径',
                    'max_participants': 30,
                    'event_time': datetime.now() + timedelta(days=7, hours=9),
                    'location': '主体育场',
                    'description': '男子100米短跑比赛'
                },
                {
                    'name': '200米短跑',
                    'category': '田径',
                    'max_participants': 30,
                    'event_time': datetime.now() + timedelta(days=7, hours=10),
                    'location': '主体育场',
                    'description': '男子200米短跑比赛'
                },
                {
                    'name': '跳远',
                    'category': '田径',
                    'max_participants': 20,
                    'event_time': datetime.now() + timedelta(days=8, hours=9),
                    'location': '跳远场',
                    'description': '男子跳远比赛'
                },
                {
                    'name': '50米自由泳',
                    'category': '游泳',
                    'max_participants': 24,
                    'event_time': datetime.now() + timedelta(days=9, hours=14),
                    'location': '游泳馆',
                    'description': '男子50米自由泳'
                },
                {
                    'name': '100米蛙泳',
                    'category': '游泳',
                    'max_participants': 24,
                    'event_time': datetime.now() + timedelta(days=9, hours=15),
                    'location': '游泳馆',
                    'description': '男子100米蛙泳'
                },
                {
                    'name': '篮球',
                    'category': '球类',
                    'max_participants': 12,
                    'event_time': datetime.now() + timedelta(days=10, hours=9),
                    'location': '篮球馆',
                    'description': '男子篮球团体赛'
                },
                {
                    'name': '乒乓球单打',
                    'category': '球类',
                    'max_participants': 32,
                    'event_time': datetime.now() + timedelta(days=10, hours=14),
                    'location': '乒乓球馆',
                    'description': '男子乒乓球单打'
                },
                {
                    'name': '羽毛球单打',
                    'category': '球类',
                    'max_participants': 32,
                    'event_time': datetime.now() + timedelta(days=11, hours=9),
                    'location': '羽毛球馆',
                    'description': '男子羽毛球单打'
                },
                {
                    'name': '体操全能',
                    'category': '体操',
                    'max_participants': 16,
                    'event_time': datetime.now() + timedelta(days=11, hours=14),
                    'location': '体操馆',
                    'description': '男子体操全能比赛'
                },
                {
                    'name': '太极拳',
                    'category': '武术',
                    'max_participants': 40,
                    'event_time': datetime.now() + timedelta(days=12, hours=9),
                    'location': '武术馆',
                    'description': '太极拳表演赛'
                }
            ]
            
            for sport_data in sports_data:
                sport = Sport(**sport_data)
                db.session.add(sport)
            
            db.session.commit()
            print('比赛项目数据已创建')
        else:
            print('比赛项目数据已存在')
        
        coach1 = User.query.filter_by(username='coach1').first()
        
        if Announcement.query.count() == 0 and coach1:
            announcements_data = [
                {
                    'title': '运动会即将开幕',
                    'content': '各位运动员、教练员：\n\n第2025届校运动会将于下周正式开幕，请各单位做好赛前准备工作。\n\n比赛时间：下周一至周五\n比赛地点：主体育场、游泳馆、各球类馆\n\n请各位运动员提前检录，预祝大家取得好成绩！\n\n竞赛组',
                    'type': 'notice',
                    'priority': 10,
                    'is_pinned': True,
                    'publisher_id': coach1.id,
                    'status': 'published',
                    'publish_time': datetime.now()
                },
                {
                    'title': '检录时间调整通知',
                    'content': '各位运动员：\n\n由于天气原因，原定于明天上午9:00进行的100米短跑项目检录时间调整为上午10:00。\n\n请相互转告，提前到达检录处。\n\n给您带来的不便，敬请谅解。',
                    'type': 'check_in',
                    'priority': 8,
                    'is_pinned': False,
                    'publisher_id': coach1.id,
                    'status': 'published',
                    'publish_time': datetime.now()
                },
                {
                    'title': '日程变更：游泳项目时间调整',
                    'content': '各位运动员：\n\n因游泳馆设备维护，原定于本周四进行的游泳项目（50米自由泳、100米蛙泳）将调整至本周五下午进行。\n\n具体时间安排：\n- 50米自由泳：周五14:00\n- 100米蛙泳：周五15:30\n\n请相关运动员注意时间调整。',
                    'type': 'schedule',
                    'priority': 9,
                    'is_pinned': False,
                    'publisher_id': coach1.id,
                    'status': 'published',
                    'publish_time': datetime.now()
                }
            ]
            
            for ann_data in announcements_data:
                announcement = Announcement(**ann_data)
                db.session.add(announcement)
            
            db.session.commit()
            print('公告数据已创建')
        else:
            print('公告数据已存在')
        
        print('='*50)
        print('种子数据初始化完成!')
        print('='*50)

if __name__ == '__main__':
    seed_database()
