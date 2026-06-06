DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS pickup_points CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS order_statuses CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS manufacturers CASCADE;
DROP TABLE IF EXISTS suppliers CASCADE;
DROP TABLE IF EXISTS roles CASCADE;

-- Создание таблиц
CREATE TABLE roles (
    role_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Таблица пользователей
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    role_id INT NOT NULL REFERENCES roles(role_id),
    full_name VARCHAR(255) NOT NULL,
    login VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- Таблица поставщиков
CREATE TABLE suppliers (
    supplier_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
);

-- Таблица производителей
CREATE TABLE manufacturers (
    manufacturer_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
);

-- Таблица категорий товаров
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE
);

-- Таблица товаров
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    article VARCHAR(20) NOT NULL UNIQUE,
    name VARCHAR(500) NOT NULL,
    unit_name VARCHAR(50) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    supplier_id INT NOT NULL REFERENCES suppliers(supplier_id),
    manufacturer_id INT NOT NULL REFERENCES manufacturers(manufacturer_id),
    category_id INT NOT NULL REFERENCES categories(category_id),
    discount_percent INT NOT NULL DEFAULT 0,
    stock_quantity INT NOT NULL DEFAULT 0,
    description TEXT,
    image_path VARCHAR(255),
    CONSTRAINT chk_products_price CHECK (price >= 0),
    CONSTRAINT chk_products_discount CHECK (discount_percent >= 0 AND discount_percent <= 100),
    CONSTRAINT chk_products_stock CHECK (stock_quantity >= 0)
);

-- Таблица пунктов выдачи заказов
CREATE TABLE pickup_points (
    pickup_point_id SERIAL PRIMARY KEY,
    address VARCHAR(500) NOT NULL UNIQUE
);

-- Таблица статусов заказов
CREATE TABLE order_statuses (
    status_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Таблица заказов
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    order_date DATE NOT NULL,
    delivery_date DATE NOT NULL,
    pickup_point_id INT NOT NULL REFERENCES pickup_points(pickup_point_id),
    user_id INT NULL REFERENCES users(user_id),
    receipt_code VARCHAR(20) NOT NULL UNIQUE,
    status_id INT NOT NULL REFERENCES order_statuses(status_id)
);

-- Таблица товаров в заказе
CREATE TABLE order_items (
    order_id INT NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_id INT NOT NULL REFERENCES products(product_id),
    quantity INT NOT NULL,
    PRIMARY KEY (order_id, product_id),
    CONSTRAINT chk_order_items_quantity CHECK (quantity > 0)
);


-- 3. ЗАПОЛНЕНИЕ СПРАВОЧНИКОВ


-- Роли
INSERT INTO roles (name) VALUES
    ('Администратор'),
    ('Менеджер'),
    ('Авторизированный клиент');

-- Поставщики
INSERT INTO suppliers (name) VALUES
    ('ВелоСтрана'),
    ('ЯндексМаркет'),
    ('Скилс'),
    ('ПерспективаГрупп'),
    ('kari');

-- Производители
INSERT INTO manufacturers (name) VALUES
    ('Slash'),
    ('Shimano'),
    ('Skill bike'),
    ('NEXT'),
    ('Aero'),
    ('Fizard'),
    ('kari');

-- Категории товаров
INSERT INTO categories (name) VALUES
    ('Велосипед взрослый горный'),
    ('Велосипед городской подростковый'),
    ('Велосипед городской взрослый'),
    ('Велосипед детский горный'),
    ('Велосипед детский городской');

-- Статусы заказов
INSERT INTO order_statuses (name) VALUES
    ('Новый'),
    ('Завершен');


-- 4. ПОЛЬЗОВАТЕЛИ

INSERT INTO users (full_name, login, password, role_id) VALUES
    ('Никифорова Весения Николаевна', '94d5ous@gmail.com', 'uzWC67', (SELECT role_id FROM roles WHERE name = 'Администратор')),
    ('Сазонов Руслан Германович', 'uth4iz@mail.com', '2L6KZG', (SELECT role_id FROM roles WHERE name = 'Администратор')),
    ('Одинцов Серафим Артёмович', '5d4zbu@tutanota.com', 'rwVDh9', (SELECT role_id FROM roles WHERE name = 'Администратор')),
    ('Ситдикова Елена Анатольевна', 'ptec8ym@yahoo.com', 'LdNyos', (SELECT role_id FROM roles WHERE name = 'Менеджер')),
    ('Ворсин Петр Евгеньевич', '1qz4kw@mail.com', 'gynQMT', (SELECT role_id FROM roles WHERE name = 'Менеджер')),
    ('Старикова Елена Павловна', '4np6se@mail.com', 'AtnDjr', (SELECT role_id FROM roles WHERE name = 'Менеджер')),
    ('Никифорова Анна Семеновна', 'yzls62@outlook.com', 'JlFRCZ', (SELECT role_id FROM roles WHERE name = 'Авторизированный клиент')),
    ('Стелина Евгения Петровна', '1diph5e@tutanota.com', '8ntwUp', (SELECT role_id FROM roles WHERE name = 'Авторизированный клиент')),
    ('Михайлюк Анна Вячеславовна', 'tjde7c@yahoo.com', 'YOyhfR', (SELECT role_id FROM roles WHERE name = 'Авторизированный клиент')),
    ('Степанов Михаил Артёмович', 'wpmrc3do@tutanota.com', 'RSbvHv', (SELECT role_id FROM roles WHERE name = 'Авторизированный клиент'));


-- 5. ТОВАРЫ

INSERT INTO products (article, name, unit_name, price, supplier_id, manufacturer_id, category_id, discount_percent, stock_quantity, description, image_path) VALUES
    ('А112Т4', 'Велосипед взрослый горный Slash Stream 27.5 колеса (2025) 17" Черный (162-172 см)', 'шт.', 19775,
     (SELECT supplier_id FROM suppliers WHERE name = 'ВелоСтрана'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Slash'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед взрослый горный'), 30, 15,
     'Горный велосипед Slash Stream 27.5 (2025) – легкий и надежный компаньон для поездок по пересеченной местности. Мощные шатуны интенсивно передают усилия мышц на вал каретки.',
     '1.jpg'),

    ('G843H5', 'Велосипед взрослый горный Slash Stream 27.5 колеса (2025) 19" Синий (172-182 см)', 'шт.', 19791,
     (SELECT supplier_id FROM suppliers WHERE name = 'ВелоСтрана'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Slash'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед взрослый горный'), 30, 9,
     'В комплектацию включены дисковые механические тормоза RPT DSC-310. Особый упор разработчики рамы данной модели сделали на увеличение прочности мест наибольшей нагрузки.',
     '2.jpg'),

    ('D325D4', 'Велосипед городской подростковый серый', 'шт.', 9919,
     (SELECT supplier_id FROM suppliers WHERE name = 'ЯндексМаркет'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Shimano'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед городской подростковый'), 5, 12,
     'Городской подростковый велосипед - идеальный выбор для активного образа жизни! Откройте для себя комфорт и свободу передвижения с нашим стильным городским велосипедом.',
     '3.jpg'),

    ('S432T5', 'Велосипед Skill Bike 3051, городской, 21 скорость, сталь, 29" колеса, черно-красный', 'шт.', 16442,
     (SELECT supplier_id FROM suppliers WHERE name = 'Скилс'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Skill bike'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед городской взрослый'), 15, 15,
     'SKILL BIKE модель 3051 - горный велосипед на спицах, обеспечивающий уверенную и комфортную езду как по городским улицам, так и по горной местности.',
     '4.jpg'),

    ('F325D4', 'Велосипед Skillbike 3052, горный, складной, рама 17 дюймов, колеса 26 дюймов, 21 скорость', 'шт.', 17985,
     (SELECT supplier_id FROM suppliers WHERE name = 'Скилс'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Skill bike'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед взрослый горный'), 18, 50,
     'SKILL BIKE модель 3052 - велосипед складной, предназначен для тех, кто ценит комфорт, стиль и максимальную мобильность. Горный велосипед легко помещается в багажник и идеально подходит для активных поездок в городской суете.',
     '5.jpg'),

    ('G432G6', 'Велосипед Skill Bike 3053, горный, двухподвесный, рама 17 дюймов, колеса 26 дюймов, 21 скорость', 'шт.', 17621,
     (SELECT supplier_id FROM suppliers WHERE name = 'Скилс'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Skill bike'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед взрослый горный'), 20, 0,
     'SKILL BIKE модель 3053 - горный велосипед на литых дисках, имеет амортизаторы как на переднем, так и на заднем колесе.',
     '6.jpg'),

    ('H542F5', 'Велосипед MILANO M300, горный, для взрослых, 26", 7 скоростей', 'шт.', 13509,
     (SELECT supplier_id FROM suppliers WHERE name = 'ПерспективаГрупп'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'NEXT'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед взрослый горный'), 4, 5,
     'Горный велосипед MILANO M300 с диаметром колес 26 дюйма подойдет для подростков и взрослых, без усилий позволит преодолевать любые непроходимые каменистые поверхности и зоны бездорожья.',
     '7.jpg'),

    ('C346F5', 'Горный велосипед скоростной, колёса 24", рама - 14", черно-красный', 'шт.', 15212,
     (SELECT supplier_id FROM suppliers WHERE name = 'ПерспективаГрупп'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Aero'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед детский горный'), 5, 4,
     'Горный велосипед – это надежный и стильный выбор для любителей активного отдыха. Удобное седло из искусственной кожи и наличие подножки добавляют удобства во время поездок.',
     '8.jpg'),

    ('F256G6', '26" Велосипед Fizard, 15" алюминий, дисковые тормоза, 21 скорость, серый', 'шт.', 15126,
     (SELECT supplier_id FROM suppliers WHERE name = 'ПерспективаГрупп'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'Fizard'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед детский горный'), 25, 3,
     'Горный велосипед Fizard — надёжный универсальный маунтинбайк для города и бездорожья.',
     '9.jpg'),

    ('J532V5', 'Велосипед двухколесный детский 14 дюймов, со светящимися колесами, черный', 'шт.', 6417,
     (SELECT supplier_id FROM suppliers WHERE name = 'kari'), (SELECT manufacturer_id FROM manufacturers WHERE name = 'kari'),
     (SELECT category_id FROM categories WHERE name = 'Велосипед детский городской'), 8, 6,
     'Велосипед двухколесный детский 14 дюймов от Kari - это надежный и безопасный транспорт для вашего ребенка.',
     'picture.png');

-- 6. ПУНКТЫ ВЫДАЧИ

INSERT INTO pickup_points (address) VALUES
    ('420151, г. Лесной, ул. Вишневая, 32'),
    ('125061, г. Лесной, ул. Подгорная, 8'),
    ('630370, г. Лесной, ул. Шоссейная, 24'),
    ('400562, г. Лесной, ул. Зеленая, 32'),
    ('614510, г. Лесной, ул. Маяковского, 47'),
    ('410542, г. Лесной, ул. Светлая, 46'),
    ('620839, г. Лесной, ул. Цветочная, 8'),
    ('443890, г. Лесной, ул. Коммунистическая, 1'),
    ('603379, г. Лесной, ул. Спортивная, 46'),
    ('603721, г. Лесной, ул. Гоголя, 41'),
    ('410172, г. Лесной, ул. Северная, 13'),
    ('614611, г. Лесной, ул. Молодежная, 50'),
    ('454311, г.Лесной, ул. Новая, 19'),
    ('660007, г.Лесной, ул. Октябрьская, 19'),
    ('603036, г. Лесной, ул. Садовая, 4'),
    ('394060, г.Лесной, ул. Фрунзе, 43'),
    ('410661, г. Лесной, ул. Школьная, 50'),
    ('625590, г. Лесной, ул. Коммунистическая, 20'),
    ('625683, г. Лесной, ул. 8 Марта'),
    ('450983, г.Лесной, ул. Комсомольская, 26'),
    ('394782, г. Лесной, ул. Чехова, 3'),
    ('603002, г. Лесной, ул. Дзержинского, 28'),
    ('450558, г. Лесной, ул. Набережная, 30'),
    ('344288, г. Лесной, ул. Чехова, 1'),
    ('614164, г.Лесной,  ул. Степная, 30'),
    ('394242, г. Лесной, ул. Коммунистическая, 43'),
    ('660540, г. Лесной, ул. Солнечная, 25'),
    ('125837, г. Лесной, ул. Шоссейная, 40'),
    ('125703, г. Лесной, ул. Партизанская, 49'),
    ('625283, г. Лесной, ул. Победы, 46'),
    ('614753, г. Лесной, ул. Полевая, 35'),
    ('426030, г. Лесной, ул. Маяковского, 44'),
    ('450375, г. Лесной ул. Клубная, 44'),
    ('625560, г. Лесной, ул. Некрасова, 12'),
    ('630201, г. Лесной, ул. Комсомольская, 17'),
    ('190949, г. Лесной, ул. Мичурина, 26');


-- 7. ЗАКАЗЫ

INSERT INTO orders (order_id, order_date, delivery_date, pickup_point_id, user_id, receipt_code, status_id) VALUES
    (1, '2023-02-27', '2023-04-20', 1, (SELECT user_id FROM users WHERE full_name = 'Степанов Михаил Артёмович'), '901', (SELECT status_id FROM order_statuses WHERE name = 'Новый')),
    (2, '2022-09-28', '2023-04-21', 2, (SELECT user_id FROM users WHERE full_name = 'Никифорова Весения Николаевна'), '902', (SELECT status_id FROM order_statuses WHERE name = 'Новый')),
    (3, '2023-03-21', '2023-04-22', 2, (SELECT user_id FROM users WHERE full_name = 'Сазонов Руслан Германович'), '903', (SELECT status_id FROM order_statuses WHERE name = 'Новый')),
    (4, '2023-02-20', '2023-04-23', 2, (SELECT user_id FROM users WHERE full_name = 'Одинцов Серафим Артёмович'), '904', (SELECT status_id FROM order_statuses WHERE name = 'Завершен')),
    (5, '2023-03-17', '2023-04-24', 2, (SELECT user_id FROM users WHERE full_name = 'Степанов Михаил Артёмович'), '905', (SELECT status_id FROM order_statuses WHERE name = 'Завершен')),
    (6, '2023-03-01', '2023-04-25', 1, (SELECT user_id FROM users WHERE full_name = 'Никифорова Весения Николаевна'), '906', (SELECT status_id FROM order_statuses WHERE name = 'Завершен')),
    (7, '2023-02-28', '2023-04-26', 3, (SELECT user_id FROM users WHERE full_name = 'Сазонов Руслан Германович'), '907', (SELECT status_id FROM order_statuses WHERE name = 'Завершен')),
    (8, '2023-03-31', '2023-04-27', 1, (SELECT user_id FROM users WHERE full_name = 'Одинцов Серафим Артёмович'), '908', (SELECT status_id FROM order_statuses WHERE name = 'Новый')),
    (9, '2023-04-02', '2023-04-28', 5, (SELECT user_id FROM users WHERE full_name = 'Степанов Михаил Артёмович'), '909', (SELECT status_id FROM order_statuses WHERE name = 'Новый')),
    (10, '2023-04-03', '2023-04-29', 1, (SELECT user_id FROM users WHERE full_name = 'Степанов Михаил Артёмович'), '910', (SELECT status_id FROM order_statuses WHERE name = 'Новый'));


-- 8. ТОВАРЫ В ЗАКАЗАХ

INSERT INTO order_items (order_id, product_id, quantity) VALUES
    (1, (SELECT product_id FROM products WHERE article = 'А112Т4'), 2),
    (1, (SELECT product_id FROM products WHERE article = 'G843H5'), 2),
    (2, (SELECT product_id FROM products WHERE article = 'G843H5'), 1),
    (2, (SELECT product_id FROM products WHERE article = 'А112Т4'), 1),
    (3, (SELECT product_id FROM products WHERE article = 'D325D4'), 10),
    (3, (SELECT product_id FROM products WHERE article = 'S432T5'), 10),
    (4, (SELECT product_id FROM products WHERE article = 'F325D4'), 5),
    (4, (SELECT product_id FROM products WHERE article = 'D325D4'), 4),
    (5, (SELECT product_id FROM products WHERE article = 'G432G6'), 20),
    (5, (SELECT product_id FROM products WHERE article = 'H542F5'), 20),
    (6, (SELECT product_id FROM products WHERE article = 'А112Т4'), 2),
    (6, (SELECT product_id FROM products WHERE article = 'G843H5'), 2),
    (7, (SELECT product_id FROM products WHERE article = 'C346F5'), 3),
    (7, (SELECT product_id FROM products WHERE article = 'F256G6'), 3),
    (8, (SELECT product_id FROM products WHERE article = 'F325D4'), 1),
    (8, (SELECT product_id FROM products WHERE article = 'G432G6'), 1),
    (9, (SELECT product_id FROM products WHERE article = 'J532V5'), 5),
    (9, (SELECT product_id FROM products WHERE article = 'F256G6'), 1),
    (10, (SELECT product_id FROM products WHERE article = 'F256G6'), 5),
    (10, (SELECT product_id FROM products WHERE article = 'J532V5'), 5);

-- 9. ОБНОВЛЕНИЕ ПОСЛЕДОВАТЕЛЬНОСТЕЙ (SERIAL)

SELECT setval(pg_get_serial_sequence('roles', 'role_id'), (SELECT MAX(role_id) FROM roles));
SELECT setval(pg_get_serial_sequence('users', 'user_id'), (SELECT MAX(user_id) FROM users));
SELECT setval(pg_get_serial_sequence('suppliers', 'supplier_id'), (SELECT MAX(supplier_id) FROM suppliers));
SELECT setval(pg_get_serial_sequence('manufacturers', 'manufacturer_id'), (SELECT MAX(manufacturer_id) FROM manufacturers));
SELECT setval(pg_get_serial_sequence('categories', 'category_id'), (SELECT MAX(category_id) FROM categories));
SELECT setval(pg_get_serial_sequence('products', 'product_id'), (SELECT MAX(product_id) FROM products));
SELECT setval(pg_get_serial_sequence('pickup_points', 'pickup_point_id'), (SELECT MAX(pickup_point_id) FROM pickup_points));
SELECT setval(pg_get_serial_sequence('order_statuses', 'status_id'), (SELECT MAX(status_id) FROM order_statuses));
SELECT setval(pg_get_serial_sequence('orders', 'order_id'), (SELECT MAX(order_id) FROM orders));