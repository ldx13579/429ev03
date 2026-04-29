from app import create_app, db
from app.models import User, Sport, Registration
from datetime import datetime, timedelta

app = create_app()

def seed_database():
    with app.app_context():
        db.create_all()
        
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
        
        print('='*50)
        print('种子数据初始化完成!')
        print('='*50)

if __name__ == '__main__':
    seed_database()
