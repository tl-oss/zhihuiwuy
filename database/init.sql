-- 创建数据库
CREATE DATABASE IF NOT EXISTS property_management DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE property_management;

-- 管理员表
CREATE TABLE IF NOT EXISTS admin (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 业主表
CREATE TABLE IF NOT EXISTS owner (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(50) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    id_card VARCHAR(18),
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 房屋表
CREATE TABLE IF NOT EXISTS house (
    id INT PRIMARY KEY AUTO_INCREMENT,
    building VARCHAR(20) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    room_number VARCHAR(20) NOT NULL,
    area DECIMAL(10, 2) NOT NULL,
    owner_id INT,
    FOREIGN KEY (owner_id) REFERENCES owner(id) ON DELETE SET NULL
);

-- 通知表
CREATE TABLE IF NOT EXISTS notice (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    publisher VARCHAR(50) NOT NULL,
    publish_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'published'
);

-- 报修表
CREATE TABLE IF NOT EXISTS repair (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    type VARCHAR(50) NOT NULL,
    owner_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    handle_time DATETIME,
    handle_result TEXT,
    FOREIGN KEY (owner_id) REFERENCES owner(id)
);

-- 投诉表
CREATE TABLE IF NOT EXISTS complaint (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    type VARCHAR(50) NOT NULL,
    owner_id INT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    reply_time DATETIME,
    reply_content TEXT,
    FOREIGN KEY (owner_id) REFERENCES owner(id)
);

-- 缴费表
CREATE TABLE IF NOT EXISTS payment (
    id INT PRIMARY KEY AUTO_INCREMENT,
    owner_id INT NOT NULL,
    type VARCHAR(50) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    year INT NOT NULL,
    month INT NOT NULL,
    status VARCHAR(20) DEFAULT 'unpaid',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    pay_time DATETIME,
    FOREIGN KEY (owner_id) REFERENCES owner(id)
);

-- 默认管理员账号（密码：111111）
INSERT INTO admin (username, password, name, phone) VALUES 
('admin', 'scrypt:32768:8:1$g38ACHHqVhg4fRYD$31803e8f8e8f0347fe18657c145806d32a0573225bd1a8ad3e748fd88c722b3d183dee942e61294ace444d8e2510c3f23abccac35d27162d7118d30f07a1db12', '系统管理员', '13800138000');

-- 测试业主数据（密码：111111）
INSERT INTO owner (username, password, name, phone, id_card) VALUES 
('zhangsan', 'scrypt:32768:8:1$g38ACHHqVhg4fRYD$31803e8f8e8f0347fe18657c145806d32a0573225bd1a8ad3e748fd88c722b3d183dee942e61294ace444d8e2510c3f23abccac35d27162d7118d30f07a1db12', '张三', '13900139001', '110101199001011234'),
('lisi', 'scrypt:32768:8:1$g38ACHHqVhg4fRYD$31803e8f8e8f0347fe18657c145806d32a0573225bd1a8ad3e748fd88c722b3d183dee942e61294ace444d8e2510c3f23abccac35d27162d7118d30f07a1db12', '李四', '13900139002', '110101199102022345'),
('wangwu', 'scrypt:32768:8:1$g38ACHHqVhg4fRYD$31803e8f8e8f0347fe18657c145806d32a0573225bd1a8ad3e748fd88c722b3d183dee942e61294ace444d8e2510c3f23abccac35d27162d7118d30f07a1db12', '王五', '13900139003', '110101199203033456'),
('zhaoliu', 'scrypt:32768:8:1$g38ACHHqVhg4fRYD$31803e8f8e8f0347fe18657c145806d32a0573225bd1a8ad3e748fd88c722b3d183dee942e61294ace444d8e2510c3f23abccac35d27162d7118d30f07a1db12', '赵六', '13900139004', '110101199304044567'),
('sunqi', 'scrypt:32768:8:1$g38ACHHqVhg4fRYD$31803e8f8e8f0347fe18657c145806d32a0573225bd1a8ad3e748fd88c722b3d183dee942e61294ace444d8e2510c3f23abccac35d27162d7118d30f07a1db12', '孙七', '13900139005', '110101199405055678');

-- 测试房屋数据
INSERT INTO house (building, unit, room_number, area, owner_id) VALUES 
('1号楼', '1单元', '101', 89.50, 1),
('1号楼', '1单元', '102', 95.00, 2),
('1号楼', '2单元', '201', 120.00, 3),
('2号楼', '1单元', '301', 105.50, 4),
('2号楼', '2单元', '502', 110.00, 5),
('3号楼', '1单元', '101', 85.00, NULL),
('3号楼', '1单元', '202', 92.50, NULL),
('3号楼', '2单元', '303', 130.00, NULL);

-- 测试通知数据
INSERT INTO notice (title, content, publisher, publish_time, status) VALUES 
('关于春节期间物业服务安排的通知', '尊敬的各位业主：春节将至，为确保大家度过一个祥和、安全的节日，现将春节期间物业服务安排通知如下：1. 物业服务中心24小时值班，值班电话：400-123-4567；2. 1月24日-2月2日暂停装修施工；3. 请业主朋友注意关好门窗，做好防火、防盗措施。祝大家新春快乐！', '物业管理处', '2026-01-20 09:00:00', 'published'),
('关于收取2026年第一季度物业费的通知', '尊敬的各位业主：根据《物业服务合同》约定，2026年第一季度物业费即将开始收取，请各位业主于2026年3月31日前完成缴费。缴费方式：1. 物业服务中心现金缴费；2. 微信/支付宝扫码缴费；3. 银行代扣。逾期未缴将产生滞纳金。感谢您的支持与配合！', '物业管理处', '2026-03-01 09:00:00', 'published'),
('小区电梯维保通知', '尊敬的各位业主：为确保电梯安全运行，物业公司将于2026年4月15日-4月20日对小区所有电梯进行年度维保。维保期间每栋楼将暂停一台电梯使用，请大家提前做好出行安排。给您带来不便，敬请谅解！', '物业管理处', '2026-04-10 09:00:00', 'published'),
('关于小区垃圾分类实施细则的通知', '尊敬的各位业主：根据市城管委要求，小区将于2026年5月1日起正式实施垃圾分类。具体安排如下：1. 投放时间：早7:00-9:00，晚18:00-20:00；2. 投放地点：各单元楼前垃圾分类点；3. 分类标准：可回收物、有害垃圾、厨余垃圾、其他垃圾。请各位业主积极配合，共同维护小区环境。', '物业管理处', '2026-04-25 09:00:00', 'published'),
('小区健身器材更新通知', '尊敬的各位业主：为提升小区居住品质，物业公司已完成对小区健身器材的更新换代。新器材包括跑步机、椭圆机、力量训练器械等，欢迎各位业主前往使用。使用时请遵守器材使用说明，注意安全。', '物业管理处', '2026-05-20 09:00:00', 'published');

-- 测试报修数据
INSERT INTO repair (title, description, type, owner_id, status, create_time, handle_time, handle_result) VALUES 
('卫生间水管漏水', '主卫生间洗手池下方水管接口处漏水，希望尽快安排维修人员上门处理。', '水电维修', 1, 'completed', '2026-05-10 09:30:00', '2026-05-10 14:30:00', '已更换水管密封圈，漏水问题已解决。'),
('客厅空调不制冷', '客厅中央空调出风口温度不够低，怀疑是需要加氟或者清洗滤网。', '家电维修', 1, 'processing', '2026-05-25 10:00:00', NULL, NULL),
('楼道灯不亮', '2单元3楼的楼道感应灯不亮了，晚上上下楼很不方便。', '公共设施', 2, 'completed', '2026-05-15 20:00:00', '2026-05-16 09:00:00', '已更换灯泡和感应器，恢复正常使用。'),
('入户门门锁损坏', '入户门的防盗门锁无法正常开启，需要更换锁芯。', '门窗维修', 3, 'pending', '2026-05-28 15:00:00', NULL, NULL),
('阳台地漏堵塞', '阳台排水地漏严重堵塞，雨天积水无法排出。', '管道疏通', 4, 'completed', '2026-05-18 11:00:00', '2026-05-18 16:00:00', '已疏通地漏，清理出大量杂物，排水恢复正常。');

-- 测试投诉数据
INSERT INTO complaint (title, content, type, owner_id, status, create_time, reply_time, reply_content) VALUES 
('楼下邻居噪音扰民', '最近一周，楼下102室住户每天晚上10点以后还在大声播放音乐，严重影响我们休息。希望物业能出面协调解决。', '邻里纠纷', 1, 'replied', '2026-05-12 22:00:00', '2026-05-13 09:00:00', '已与102室业主沟通，对方表示会注意音量，晚上10点后不再播放音乐。如再发生类似情况，请及时联系物业。'),
('小区停车秩序混乱', '最近小区内车辆乱停乱放现象严重，经常占用消防通道和人行通道，存在安全隐患。希望物业加强管理。', '物业服务', 2, 'processing', '2026-05-20 10:00:00', NULL, NULL),
('保洁清扫不及时', '我家所在楼层的楼道已经有三天没有清扫了，地面有很多垃圾。希望物业能提高保洁质量。', '物业服务', 3, 'closed', '2026-05-08 14:00:00', '2026-05-09 09:00:00', '已对保洁人员进行批评教育，并要求当天完成清扫。今后会加强检查监督。'),
('绿化带被破坏', '3号楼前的绿化带有部分草坪被人踩踏，还有几株灌木被损坏。希望物业能尽快修复并加强管理。', '公共环境', 4, 'pending', '2026-05-27 16:00:00', NULL, NULL),
('快递丢失问题', '最近小区快递柜不够用，很多快递被放在门卫室，我已经丢失了两个快递。希望物业能解决这个问题。', '物业服务', 5, 'replied', '2026-05-22 11:00:00', '2026-05-23 09:00:00', '已协调快递柜运营商增加柜子数量，预计6月中旬可安装完成。同时建议业主尽量选择送货上门服务。');

-- 测试缴费数据
INSERT INTO payment (owner_id, type, amount, year, month, status, create_time, pay_time) VALUES 
(1, '物业费', 268.50, 2026, 1, 'paid', '2026-01-01 00:00:00', '2026-01-15 10:30:00'),
(1, '物业费', 268.50, 2026, 2, 'paid', '2026-02-01 00:00:00', '2026-02-10 14:20:00'),
(1, '物业费', 268.50, 2026, 3, 'paid', '2026-03-01 00:00:00', '2026-03-20 09:15:00'),
(1, '物业费', 268.50, 2026, 4, 'unpaid', '2026-04-01 00:00:00', NULL),
(1, '物业费', 268.50, 2026, 5, 'unpaid', '2026-05-01 00:00:00', NULL),
(2, '物业费', 285.00, 2026, 1, 'paid', '2026-01-01 00:00:00', '2026-01-20 11:00:00'),
(2, '物业费', 285.00, 2026, 2, 'paid', '2026-02-01 00:00:00', '2026-02-15 15:30:00'),
(2, '物业费', 285.00, 2026, 3, 'unpaid', '2026-03-01 00:00:00', NULL),
(2, '物业费', 285.00, 2026, 4, 'unpaid', '2026-04-01 00:00:00', NULL),
(2, '物业费', 285.00, 2026, 5, 'unpaid', '2026-05-01 00:00:00', NULL),
(3, '物业费', 360.00, 2026, 1, 'paid', '2026-01-01 00:00:00', '2026-01-10 09:00:00'),
(3, '物业费', 360.00, 2026, 2, 'paid', '2026-02-01 00:00:00', '2026-02-08 10:30:00'),
(3, '物业费', 360.00, 2026, 3, 'paid', '2026-03-01 00:00:00', '2026-03-12 14:00:00'),
(3, '物业费', 360.00, 2026, 4, 'paid', '2026-04-01 00:00:00', '2026-04-15 11:20:00'),
(3, '物业费', 360.00, 2026, 5, 'paid', '2026-05-01 00:00:00', '2026-05-05 16:45:00'),
(4, '物业费', 316.50, 2026, 1, 'paid', '2026-01-01 00:00:00', '2026-01-18 13:00:00'),
(4, '物业费', 316.50, 2026, 2, 'unpaid', '2026-02-01 00:00:00', NULL),
(4, '物业费', 316.50, 2026, 3, 'unpaid', '2026-03-01 00:00:00', NULL),
(4, '物业费', 316.50, 2026, 4, 'unpaid', '2026-04-01 00:00:00', NULL),
(4, '物业费', 316.50, 2026, 5, 'unpaid', '2026-05-01 00:00:00', NULL),
(5, '物业费', 330.00, 2026, 1, 'paid', '2026-01-01 00:00:00', '2026-01-22 09:30:00'),
(5, '物业费', 330.00, 2026, 2, 'paid', '2026-02-01 00:00:00', '2026-02-18 14:15:00'),
(5, '物业费', 330.00, 2026, 3, 'paid', '2026-03-01 00:00:00', '2026-03-25 10:45:00'),
(5, '物业费', 330.00, 2026, 4, 'unpaid', '2026-04-01 00:00:00', NULL),
(5, '物业费', 330.00, 2026, 5, 'unpaid', '2026-05-01 00:00:00', NULL);

