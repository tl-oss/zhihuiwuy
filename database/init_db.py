import pymysql
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '111111',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

DB_NAME = 'property_management'

def init_database():
    password_hash = generate_password_hash('111111')
    print(f"Password hash: {password_hash}")
    
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute(f"USE {DB_NAME}")
        
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("DROP TABLE IF EXISTS payment")
        cursor.execute("DROP TABLE IF EXISTS complaint")
        cursor.execute("DROP TABLE IF EXISTS repair")
        cursor.execute("DROP TABLE IF EXISTS notice")
        cursor.execute("DROP TABLE IF EXISTS house")
        cursor.execute("DROP TABLE IF EXISTS owner")
        cursor.execute("DROP TABLE IF EXISTS admin")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        
        create_admin_table = """
        CREATE TABLE admin (
            id INT PRIMARY KEY AUTO_INCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            name VARCHAR(50) NOT NULL,
            phone VARCHAR(20),
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_admin_table)
        
        create_owner_table = """
        CREATE TABLE owner (
            id INT PRIMARY KEY AUTO_INCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            name VARCHAR(50) NOT NULL,
            phone VARCHAR(20) NOT NULL,
            id_card VARCHAR(18),
            house_id INT,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_owner_table)
        
        create_house_table = """
        CREATE TABLE house (
            id INT PRIMARY KEY AUTO_INCREMENT,
            building VARCHAR(20) NOT NULL,
            unit VARCHAR(20) NOT NULL,
            room_number VARCHAR(20) NOT NULL,
            area DECIMAL(10, 2) NOT NULL,
            owner_id INT,
            FOREIGN KEY (owner_id) REFERENCES owner(id) ON DELETE SET NULL
        )
        """
        cursor.execute(create_house_table)
        
        create_notice_table = """
        CREATE TABLE notice (
            id INT PRIMARY KEY AUTO_INCREMENT,
            title VARCHAR(200) NOT NULL,
            content TEXT NOT NULL,
            publisher VARCHAR(50) NOT NULL,
            publish_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            status VARCHAR(20) DEFAULT 'published'
        )
        """
        cursor.execute(create_notice_table)
        
        create_repair_table = """
        CREATE TABLE repair (
            id INT PRIMARY KEY AUTO_INCREMENT,
            title VARCHAR(200) NOT NULL,
            description TEXT NOT NULL,
            type VARCHAR(50) NOT NULL,
            owner_id INT NOT NULL,
            status VARCHAR(20) DEFAULT 'pending',
            result TEXT,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            update_time DATETIME,
            FOREIGN KEY (owner_id) REFERENCES owner(id)
        )
        """
        cursor.execute(create_repair_table)
        
        create_complaint_table = """
        CREATE TABLE complaint (
            id INT PRIMARY KEY AUTO_INCREMENT,
            title VARCHAR(200) NOT NULL,
            content TEXT NOT NULL,
            type VARCHAR(50) NOT NULL,
            owner_id INT NOT NULL,
            status VARCHAR(20) DEFAULT 'pending',
            reply TEXT,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            reply_time DATETIME,
            FOREIGN KEY (owner_id) REFERENCES owner(id)
        )
        """
        cursor.execute(create_complaint_table)
        
        create_payment_table = """
        CREATE TABLE payment (
            id INT PRIMARY KEY AUTO_INCREMENT,
            owner_id INT NOT NULL,
            type VARCHAR(50) NOT NULL,
            amount DECIMAL(10, 2) NOT NULL,
            billing_month VARCHAR(7) NOT NULL,
            status VARCHAR(20) DEFAULT 'unpaid',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            payment_time DATETIME,
            FOREIGN KEY (owner_id) REFERENCES owner(id)
        )
        """
        cursor.execute(create_payment_table)
        
        cursor.execute(
            "INSERT INTO admin (username, password, name, phone) VALUES (%s, %s, %s, %s)",
            ('admin', password_hash, '系统管理员', '13800138000')
        )
        
        owners = [
            ('zhangsan', password_hash, '张三', '13800138001', '110101199001011234'),
            ('lisi', password_hash, '李四', '13800138002', '110101199102022345'),
            ('wangwu', password_hash, '王五', '13800138003', '110101199203033456'),
            ('zhaoliu', password_hash, '赵六', '13800138004', '110101199304044567'),
            ('qianqi', password_hash, '钱七', '13800138005', '110101199405055678')
        ]
        cursor.executemany(
            "INSERT INTO owner (username, password, name, phone, id_card) VALUES (%s, %s, %s, %s, %s)",
            owners
        )
        
        houses = [
            ('1号楼', '1单元', '101', 89.50, 1),
            ('1号楼', '1单元', '201', 95.00, 2),
            ('1号楼', '2单元', '301', 120.00, 3),
            ('2号楼', '1单元', '101', 105.50, 4),
            ('2号楼', '1单元', '201', 110.00, 5),
            ('2号楼', '2单元', '502', 92.50, None),
            ('3号楼', '1单元', '101', 85.00, None),
            ('3号楼', '2单元', '303', 130.00, None)
        ]
        cursor.executemany(
            "INSERT INTO house (building, unit, room_number, area, owner_id) VALUES (%s, %s, %s, %s, %s)",
            houses
        )
        
        cursor.execute("UPDATE owner SET house_id = 1 WHERE id = 1")
        cursor.execute("UPDATE owner SET house_id = 2 WHERE id = 2")
        cursor.execute("UPDATE owner SET house_id = 3 WHERE id = 3")
        cursor.execute("UPDATE owner SET house_id = 4 WHERE id = 4")
        cursor.execute("UPDATE owner SET house_id = 5 WHERE id = 5")
        
        notices = [
            ('关于春节期间物业服务安排的通知', '尊敬的各位业主：春节将至，为确保大家度过一个祥和、安全的节日，现将春节期间物业服务安排通知如下：1. 物业服务中心24小时值班，值班电话：400-123-4567；2. 1月24日-2月2日暂停装修施工；3. 请业主朋友注意关好门窗，做好防火、防盗措施。祝大家新春快乐！', '物业管理处', '2026-01-20 09:00:00', 'published'),
            ('关于收取2026年第一季度物业费的通知', '尊敬的各位业主：根据《物业服务合同》约定，2026年第一季度物业费即将开始收取，请各位业主于2026年3月31日前完成缴费。缴费方式：1. 物业服务中心现金缴费；2. 微信/支付宝扫码缴费；3. 银行代扣。逾期未缴将产生滞纳金。感谢您的支持与配合！', '物业管理处', '2026-03-01 09:00:00', 'published'),
            ('小区电梯维保通知', '尊敬的各位业主：为确保电梯安全运行，物业公司将于2026年4月15日-4月20日对小区所有电梯进行年度维保。维保期间每栋楼将暂停一台电梯使用，请大家提前做好出行安排。给您带来不便，敬请谅解！', '物业管理处', '2026-04-10 09:00:00', 'published'),
            ('关于小区垃圾分类实施细则的通知', '尊敬的各位业主：根据市城管委要求，小区将于2026年5月1日起正式实施垃圾分类。具体安排如下：1. 投放时间：早7:00-9:00，晚18:00-20:00；2. 投放地点：各单元楼前垃圾分类点；3. 分类标准：可回收物、有害垃圾、厨余垃圾、其他垃圾。请各位业主积极配合，共同维护小区环境。', '物业管理处', '2026-04-25 09:00:00', 'published'),
            ('小区健身器材更新通知', '尊敬的各位业主：为提升小区居住品质，物业公司已完成对小区健身器材的更新换代。新器材包括跑步机、椭圆机、力量训练器械等，欢迎各位业主前往使用。使用时请遵守器材使用说明，注意安全。', '物业管理处', '2026-05-20 09:00:00', 'published')
        ]
        cursor.executemany(
            "INSERT INTO notice (title, content, publisher, publish_time, status) VALUES (%s, %s, %s, %s, %s)",
            notices
        )
        
        repairs = [
            ('客厅灯不亮', '家里客厅的吸顶灯不亮了，开关按了没反应，需要维修。', 'electrical', 1, 'pending', None, '2026-05-25 10:30:00', None),
            ('水龙头漏水', '厨房水龙头一直滴水，关不紧，需要更换。', 'electrical', 1, 'processing', '已安排维修人员明天上午上门处理', '2026-05-24 14:20:00', '2026-05-24 16:00:00'),
            ('窗户密封条老化', '主卧窗户密封条老化，漏风严重，需要更换。', 'structure', 2, 'completed', '已更换新的密封条，问题已解决。', '2026-05-20 09:15:00', '2026-05-22 11:30:00'),
            ('电梯故障', '2号楼1单元电梯经常出现异响，运行不平稳。', 'equipment', 3, 'pending', None, '2026-05-26 08:45:00', None),
            ('小区路灯损坏', '小区西门入口处的路灯坏了，晚上很黑不安全。', 'public', 4, 'completed', '已更换灯泡，恢复正常照明。', '2026-05-18 19:30:00', '2026-05-19 10:00:00')
        ]
        cursor.executemany(
            "INSERT INTO repair (title, description, type, owner_id, status, result, create_time, update_time) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            repairs
        )
        
        complaints = [
            ('楼下广场舞噪音太大', '每天晚上楼下广场都有人跳广场舞，音乐声音很大，严重影响孩子学习和休息。', 'noise', 1, 'pending', None, '2026-05-25 20:00:00', None),
            ('物业服务态度差', '昨天去物业办事，工作人员态度很不耐烦，问问题也不认真回答。', 'service', 2, 'processing', '已对相关工作人员进行批评教育，后续会加强培训。', '2026-05-23 11:30:00', '2026-05-24 09:00:00'),
            ('楼道卫生不干净', '我们单元的楼道已经好几天没人打扫了，地面有很多垃圾和灰尘。', 'environment', 3, 'replied', '已安排保洁人员清理，后续会加强检查。', '2026-05-21 15:45:00', '2026-05-22 10:00:00'),
            ('小区车辆乱停', '小区内车辆乱停乱放严重，经常占用消防通道，存在安全隐患。', 'security', 4, 'pending', None, '2026-05-26 07:30:00', None),
            ('门禁系统坏了', '单元门的门禁系统坏了很久了，任何人都可以随便进出，很不安全。', 'facility', 5, 'processing', '已联系厂家维修，预计本周内修复。', '2026-05-20 16:20:00', '2026-05-21 09:00:00')
        ]
        cursor.executemany(
            "INSERT INTO complaint (title, content, type, owner_id, status, reply, create_time, reply_time) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            complaints
        )
        
        payment_types = [
            ('property', 1.5),
            ('water', 5.0),
            ('electricity', 0.6),
            ('gas', 2.5),
            ('maintenance', 0.3)
        ]
        
        type_names = {
            'property': '物业费',
            'water': '水费',
            'electricity': '电费',
            'gas': '燃气费',
            'maintenance': '维修费'
        }
        
        payments = []
        base_date = datetime(2026, 1, 1)
        for owner_id in range(1, 6):
            for month_offset in range(5):
                bill_date = base_date + timedelta(days=month_offset * 30)
                billing_month = bill_date.strftime('%Y-%m')
                
                for p_type, price in payment_types:
                    if p_type == 'property':
                        amount = round(price * 100, 2)
                    elif p_type == 'water':
                        amount = round(price * 5, 2)
                    elif p_type == 'electricity':
                        amount = round(price * 200, 2)
                    elif p_type == 'gas':
                        amount = round(price * 30, 2)
                    else:
                        amount = round(price * 50, 2)
                    
                    status = 'paid' if month_offset < 3 else 'unpaid'
                    payment_time = bill_date + timedelta(days=15) if status == 'paid' else None
                    
                    payments.append((
                        owner_id,
                        p_type,
                        amount,
                        billing_month,
                        status,
                        bill_date,
                        payment_time
                    ))
        
        cursor.executemany(
            "INSERT INTO payment (owner_id, type, amount, billing_month, status, create_time, payment_time) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            payments
        )
        
        conn.commit()
        print("Database initialized successfully!")
        print(f"Admin account: admin / 111111")
        print(f"5 owner accounts created (password: 111111)")
        print(f"8 houses created")
        print(f"5 notices created")
        print(f"5 repairs created")
        print(f"5 complaints created")
        print(f"{len(payments)} payments created")
        
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    init_database()
