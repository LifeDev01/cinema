CREATE DATABASE cinema;
USE cinema;

CREATE TABLE `Genres` (
  `id` int NOT NULL,
  `name` varchar(100) NOT NULL
) ENGINE=InnoDB;

INSERT INTO `Genres` (`id`, `name`) VALUES
(6, 'gg'),
(1, 'Боевик'),
(2, 'Комедия'),
(3, 'Фантастика');

CREATE TABLE `Halls` (
  `id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  `rows_count` int NOT NULL,
  `seats_per_row` int NOT NULL
) ENGINE=InnoDB;

INSERT INTO `Halls` (`id`, `name`, `rows_count`, `seats_per_row`) VALUES
(1, 'Зал 1', 5, 10),
(2, 'Зал VIP', 5, 5);

CREATE TABLE `Movies` (
  `id` int NOT NULL,
  `title` varchar(255) NOT NULL,
  `genre_id` int NOT NULL,
  `duration_min` int NOT NULL,
  `age_limit` int NOT NULL,
  `release_date` date NOT NULL,
  `description` text,
  `is_available` tinyint(1) NOT NULL DEFAULT '1'
) ENGINE=InnoDB;

INSERT INTO `Movies` (`id`, `title`, `genre_id`, `duration_min`, `age_limit`, `release_date`, `description`, `is_available`) VALUES
(1, 'Фильм 1', 1, 120, 16, '2026-01-01', 'Описание фильма', 1),
(2, 'Джентльмены1', 1, 114, 16, '2020-01-01', 'Криминальная комедия Гая Ричи о наркобароне.', 1),
(3, 'Назад в будущее', 3, 116, 12, '1985-07-03', 'Культовая фантастика про путешествия во времени.', 1),
(4, 'Один дома', 2, 103, 6, '1990-11-16', 'Рождественская комедия про мальчика, оставшегося дома.', 1),
(5, 'test', 6, 111, 7, '2001-11-11', 'ha', 1);

CREATE TABLE `Orders` (
  `id` int NOT NULL,
  `profile_id` int NOT NULL,
  `session_id` int NOT NULL,
  `order_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `total_price` decimal(10,2) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'pending'
) ENGINE=InnoDB;

INSERT INTO `Orders` (`id`, `profile_id`, `session_id`, `order_date`, `total_price`, `status`) VALUES
(3, 1, 1, '2026-12-08 19:45:23', '1000.00', 'paid'),
(4, 3, 1, '2026-12-08 20:15:16', '500.00', 'paid'),
(5, 1, 1, '2026-12-08 20:16:16', '500.00', 'paid'),
(6, 1, 1, '2026-12-08 20:16:39', '500.00', 'paid'),
(7, 1, 1, '2026-12-08 20:16:51', '500.00', 'paid'),
(8, 1, 1, '2026-12-08 20:17:01', '500.00', 'paid'),
(9, 1, 1, '2026-12-08 20:18:23', '500.00', 'paid'),
(10, 3, 1, '2026-12-08 20:20:51', '500.00', 'cancelled'),
(11, 3, 2, '2026-12-11 18:53:53', '1.00', 'pending');

CREATE TABLE `Profiles` (
  `id` int NOT NULL,
  `role_id` int NOT NULL,
  `login` varchar(30) NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `email` varchar(255) DEFAULT NULL,
  `birth_date` date DEFAULT NULL
) ENGINE=InnoDB;

INSERT INTO `Profiles` (`id`, `role_id`, `login`, `password`, `full_name`, `phone`, `email`, `birth_date`) VALUES
(1, 1, 'admin', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Администратор', '79000000001', 'admin@cinema.ru', '1980-01-01'),
(2, 2, 'employee', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Сотрудник', '79000000002', 'employee@cinema.ru', '1990-01-01'),
(3, 3, 'client', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'Клиент', '79000000003', 'client@cinema.ru', '2000-01-01'),
(4, 2, '4', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'fio', '123411', 'may@ru', NULL),
(5, 3, 'login', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'fio', '123456', 'may@ru', NULL),
(7, 3, 'login1', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'fio', '12345', 'may@ru', NULL),
(8, 3, '123', 'a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3', 'fio', NULL, NULL, NULL),
(9, 3, '1235', '310ced37200b1a0dae25edb263fe52c491f6e467268acab0ffec06666e2ed959', 'fio', '123456', 'ma@ru', NULL);

CREATE TABLE `Role` (
  `id` int NOT NULL,
  `name` varchar(20) NOT NULL
) ENGINE=InnoDB;

INSERT INTO `Role` (`id`, `name`) VALUES
(1, 'admin'),
(3, 'client'),
(2, 'employee');

CREATE TABLE `Seats` (
  `id` int NOT NULL,
  `hall_id` int NOT NULL,
  `row_num` int NOT NULL,
  `seat_num` int NOT NULL
) ENGINE=InnoDB;

INSERT INTO `Seats` (`id`, `hall_id`, `row_num`, `seat_num`) VALUES
(2, 1, 1, 1),
(3, 1, 1, 2),
(4, 1, 1, 3),
(5, 1, 1, 4),
(6, 1, 1, 5),
(7, 1, 1, 6),
(8, 1, 1, 7),
(9, 1, 1, 8),
(10, 1, 1, 9),
(11, 1, 1, 10),
(12, 1, 2, 1),
(13, 1, 2, 2),
(14, 1, 2, 3),
(15, 1, 2, 4),
(16, 1, 2, 5),
(17, 1, 2, 6),
(18, 1, 2, 7),
(19, 1, 2, 8),
(20, 1, 2, 9),
(21, 1, 2, 10),
(22, 1, 3, 1),
(23, 1, 3, 2),
(24, 1, 3, 3),
(25, 1, 3, 4),
(26, 1, 3, 5),
(27, 1, 3, 6),
(28, 1, 3, 7),
(29, 1, 3, 8),
(30, 1, 3, 9),
(31, 1, 3, 10),
(32, 1, 4, 1),
(33, 1, 4, 2),
(34, 1, 4, 3),
(35, 1, 4, 4),
(36, 1, 4, 5),
(37, 1, 4, 6),
(38, 1, 4, 7),
(39, 1, 4, 8),
(40, 1, 4, 9),
(41, 1, 4, 10),
(42, 1, 5, 1),
(43, 1, 5, 2),
(44, 1, 5, 3),
(45, 1, 5, 4),
(46, 1, 5, 5),
(47, 1, 5, 6),
(48, 1, 5, 7),
(49, 1, 5, 8),
(50, 1, 5, 9),
(51, 1, 5, 10),
(52, 2, 1, 1),
(53, 2, 1, 2),
(54, 2, 1, 3),
(55, 2, 1, 4),
(56, 2, 1, 5),
(57, 2, 2, 1),
(58, 2, 2, 2),
(59, 2, 2, 3),
(60, 2, 2, 4),
(61, 2, 2, 5),
(62, 2, 3, 1),
(63, 2, 3, 2),
(64, 2, 3, 3),
(65, 2, 3, 4),
(66, 2, 3, 5),
(67, 2, 4, 1),
(68, 2, 4, 2),
(69, 2, 4, 3),
(70, 2, 4, 4),
(71, 2, 4, 5),
(72, 2, 5, 1),
(73, 2, 5, 2),
(74, 2, 5, 3),
(75, 2, 5, 4),
(76, 2, 5, 5);

CREATE TABLE `Sessions` (
  `id` int NOT NULL,
  `movie_id` int NOT NULL,
  `hall_id` int NOT NULL,
  `session_date` date NOT NULL,
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  `price` decimal(10,2) NOT NULL
) ENGINE=InnoDB;

INSERT INTO `Sessions` (`id`, `movie_id`, `hall_id`, `session_date`, `start_time`, `end_time`, `price`) VALUES
(1, 1, 1, '2026-12-10', '18:00:00', '20:00:00', '500.00'),
(2, 5, 2, '2022-06-12', '16:15:00', '18:06:00', '1.00'),
(3, 3, 1, '2002-11-11', '11:11:00', '13:07:00', '12.00');

CREATE TABLE `Tickets` (
  `id` int NOT NULL,
  `order_id` int NOT NULL,
  `session_id` int NOT NULL,
  `seat_id` int NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'booked'
) ENGINE=InnoDB;

INSERT INTO `Tickets` (`id`, `order_id`, `session_id`, `seat_id`, `price`, `status`) VALUES
(3, 3, 1, 3, '500.00', 'paid'),
(4, 3, 1, 4, '500.00', 'paid'),
(5, 4, 1, 5, '500.00', 'paid'),
(6, 5, 1, 16, '500.00', 'paid'),
(7, 6, 1, 45, '500.00', 'paid'),
(8, 7, 1, 25, '500.00', 'paid'),
(9, 8, 1, 27, '500.00', 'paid'),
(10, 9, 1, 28, '500.00', 'paid'),
(11, 10, 1, 13, '500.00', 'cancelled'),
(12, 11, 2, 76, '1.00', 'booked');

ALTER TABLE `Genres`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

ALTER TABLE `Halls`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

ALTER TABLE `Movies`
  ADD PRIMARY KEY (`id`),
  ADD KEY `genre_id` (`genre_id`);

ALTER TABLE `Orders`
  ADD PRIMARY KEY (`id`),
  ADD KEY `profile_id` (`profile_id`),
  ADD KEY `session_id` (`session_id`);

ALTER TABLE `Profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `login` (`login`),
  ADD KEY `role_id` (`role_id`);

ALTER TABLE `Role`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

ALTER TABLE `Seats`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `hall_id` (`hall_id`,`row_num`,`seat_num`);

ALTER TABLE `Sessions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `movie_id` (`movie_id`),
  ADD KEY `hall_id` (`hall_id`);

ALTER TABLE `Tickets`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `session_id` (`session_id`,`seat_id`),
  ADD KEY `order_id` (`order_id`),
  ADD KEY `seat_id` (`seat_id`);

ALTER TABLE `Genres`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

ALTER TABLE `Halls`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

ALTER TABLE `Movies`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

ALTER TABLE `Orders`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

ALTER TABLE `Profiles`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

ALTER TABLE `Role`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

ALTER TABLE `Seats`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=77;

ALTER TABLE `Sessions`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

ALTER TABLE `Tickets`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

ALTER TABLE `Movies`
  ADD CONSTRAINT `movies_ibfk_1` FOREIGN KEY (`genre_id`) REFERENCES `Genres` (`id`);

ALTER TABLE `Orders`
  ADD CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`profile_id`) REFERENCES `Profiles` (`id`),
  ADD CONSTRAINT `orders_ibfk_2` FOREIGN KEY (`session_id`) REFERENCES `Sessions` (`id`);

ALTER TABLE `Profiles`
  ADD CONSTRAINT `profiles_ibfk_1` FOREIGN KEY (`role_id`) REFERENCES `Role` (`id`);

ALTER TABLE `Seats`
  ADD CONSTRAINT `seats_ibfk_1` FOREIGN KEY (`hall_id`) REFERENCES `Halls` (`id`);

ALTER TABLE `Sessions`
  ADD CONSTRAINT `sessions_ibfk_1` FOREIGN KEY (`movie_id`) REFERENCES `Movies` (`id`),
  ADD CONSTRAINT `sessions_ibfk_2` FOREIGN KEY (`hall_id`) REFERENCES `Halls` (`id`);

ALTER TABLE `Tickets`
  ADD CONSTRAINT `tickets_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `Orders` (`id`),
  ADD CONSTRAINT `tickets_ibfk_2` FOREIGN KEY (`session_id`) REFERENCES `Sessions` (`id`),
  ADD CONSTRAINT `tickets_ibfk_3` FOREIGN KEY (`seat_id`) REFERENCES `Seats` (`id`);

COMMIT;