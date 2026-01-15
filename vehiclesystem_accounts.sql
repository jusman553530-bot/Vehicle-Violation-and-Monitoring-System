-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jan 15, 2026 at 12:19 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `vehiclesystem_accounts`
--

-- --------------------------------------------------------

--
-- Table structure for table `activity_logs`
--

CREATE TABLE `activity_logs` (
  `id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `user_name` varchar(100) NOT NULL,
  `action` varchar(50) NOT NULL,
  `details` text DEFAULT NULL,
  `timestamp` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `activity_logs`
--

INSERT INTO `activity_logs` (`id`, `user_id`, `user_name`, `action`, `details`, `timestamp`) VALUES
(1, 1, 'Admin User', 'Created Violation', 'Vehicle: ADS-732 | Type: No Seatbelt | Fine: $200.0 | Location: Ponce St.', '2025-12-16 14:59:50'),
(2, 1, 'Admin User', 'Created User', 'Created new user: Haris Usman (haris@pogi.com)', '2025-12-16 15:09:41'),
(3, 1, 'Admin User', 'Created User', 'Created new user: Vincent Torrejas (vince@umindanao.edu.ph)', '2025-12-16 15:37:08'),
(4, 1, 'Admin User', 'Created User', 'Created new user: Earth Justin Lim (ert@wavetoearth.com)', '2025-12-16 15:37:38'),
(5, 1, 'Admin User', 'Created User', 'Created new user: Ed Clarence Mongas (ed@ambot.com)', '2025-12-16 15:38:09'),
(6, 6, 'Haris Usman', 'Created Violation', 'Vehicle: DSA-123 | Type: No Seatbelt | Fine: $200.0 | Location: Juacinto St.', '2025-12-16 16:17:08'),
(7, 6, 'Haris Usman', 'Created Violation', 'Vehicle: KJA-675 | Type: Illegal Parking | Fine: $150.0 | Location: Mac Arthur Highway', '2025-12-16 16:17:32'),
(8, 6, 'Staff1', 'Resolved Violation', 'Vehicle: DSA-123 | Type: No Seatbelt', '2025-12-16 16:17:38'),
(9, 12, 'Vincent Torrejas', 'Created Violation', 'Vehicle: RSA-127 | Type: Others | Fine: $325.0 | Location: Sandawa Highway', '2025-12-16 16:18:23'),
(10, 12, 'Vincent Torrejas', 'Created Violation', 'Vehicle: AHJ-861 | Type: Reckless Driving | Fine: $300.0 | Location: Magallanes St.', '2025-12-16 16:18:54'),
(11, 12, 'Staff2', 'Resolved Violation', 'Vehicle: AHJ-861 | Type: Reckless Driving', '2025-12-16 16:18:58'),
(12, 12, 'Vincent Torrejas', 'Created Violation', 'Vehicle: GSA-921 | Type: Running Red Lights | Fine: $120.0 | Location: San Pedro St.', '2025-12-16 16:19:50'),
(13, 13, 'Earth Justin Lim', 'Created Violation', 'Vehicle: HAV-613 | Type: D.U.I | Fine: $240.0 | Location: Roxas St.', '2025-12-16 16:20:45'),
(14, 13, 'Staff3', 'Resolved Violation', 'Vehicle: HAV-613 | Type: D.U.I', '2025-12-16 16:20:49'),
(15, 14, 'Ed Clarence Mongas', 'Created Violation', 'Vehicle: LKA-864 | Type: Running Red Lights | Fine: $120.0 | Location: Downtown St.', '2025-12-16 16:22:05'),
(16, 1, 'Admin User', 'Created Violation', 'Vehicle: HSA-217 | Type: Speeding | Fine: $200.0 | Location: Juacinto St.', '2025-12-17 11:23:17'),
(17, 1, 'Admin User', 'Created User', 'Created new user: Jhon Abueva (jhon@@gmail.com)', '2025-12-17 11:26:05'),
(18, 6, 'Haris Usman', 'Created Violation', 'Vehicle: JAG-132 | Type: Running Red Lights | Fine: $300.0 | Location: Downtown', '2025-12-17 11:29:41'),
(19, 1, 'Admin User', 'Created Violation', 'Vehicle: SAH-237 | Type: Speeding | Fine: $200.0 | Location: Ponce St.', '2025-12-18 05:54:56'),
(20, 1, 'Admin User', 'Resolved Violation', 'Vehicle: SAH-237 | Type: Speeding', '2025-12-18 06:01:47'),
(21, 1, 'Admin User', 'Resolved Violation', 'Vehicle: JAG-132 | Type: Running Red Lights', '2025-12-18 06:01:50'),
(22, 1, 'Admin User', 'Created Violation', 'Vehicle: JGH-126 | Type: D.U.I | Fine: $200.00 | Location: Ecoland Phase 1', '2025-12-18 16:33:07'),
(23, 1, 'Admin User', 'Created Violation', 'Vehicle: POK-981 | Type: Reckless Driving | Fine: $200.00 | Location: Matine Crossing', '2025-12-18 20:08:35'),
(24, 6, 'Haris Usman', 'Created Violation', 'Vehicle: AKS-218 | Type: No Seatbelt | Fine: $200.00 | Location: Matina Crossing', '2025-12-18 20:11:07'),
(25, 6, 'Haris Usman', 'Created Violation', 'Vehicle: ABS-271 | Type: Running Red Lights | Fine: $200.00 | Location: Ecoland Phase 2', '2025-12-19 07:18:44'),
(26, 6, 'Haris Usman', 'Resolved Violation', 'Vehicle: ABS-271 | Type: Running Red Lights', '2025-12-19 07:37:06'),
(27, 1, 'Admin User', 'Updated User', 'Changed status for Jhon Abueva to inactive', '2025-12-19 10:40:02'),
(28, 1, 'Admin User', 'Updated User', 'Changed status for Jhon Abueva to active', '2025-12-19 10:40:07');

-- --------------------------------------------------------

--
-- Table structure for table `status`
--

CREATE TABLE `status` (
  `id` int(11) NOT NULL,
  `status_name` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `status`
--

INSERT INTO `status` (`id`, `status_name`) VALUES
(1, 'active'),
(2, 'inactive'),
(3, 'pending'),
(4, 'resolved');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `username` varchar(50) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(100) NOT NULL,
  `role` varchar(20) NOT NULL,
  `status_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `name`, `username`, `email`, `password`, `role`, `status_id`, `created_at`) VALUES
(1, 'Admin User', 'admin', 'admin@system.com', 'admin123', 'admin', 1, '2025-12-16 14:55:31'),
(6, 'Haris Usman', 'Staff1', 'haris@pogi.com', '12345678', 'staff', 1, '2025-12-16 15:09:41'),
(12, 'Vincent Torrejas', 'Staff2', 'vince@umindanao.edu.ph', '123123123', 'staff', 1, '2025-12-16 15:37:08'),
(13, 'Earth Justin Lim', 'Staff3', 'ert@wavetoearth.com', '123123123', 'staff', 1, '2025-12-16 15:37:38'),
(14, 'Ed Clarence Mongas', 'Staff4', 'ed@ambot.com', '123123123', 'staff', 1, '2025-12-16 15:38:09'),
(32, 'Jhon Abueva', 'Staff5', 'jhon@@gmail.com', '123123123', 'staff', 1, '2025-12-17 11:26:05');

-- --------------------------------------------------------

--
-- Table structure for table `violations`
--

CREATE TABLE `violations` (
  `id` int(11) NOT NULL,
  `vehicle_number` varchar(20) NOT NULL,
  `violation_type_id` int(11) NOT NULL,
  `location` varchar(200) NOT NULL,
  `violation_date` date NOT NULL,
  `violation_time` time NOT NULL,
  `fine_amount` decimal(10,2) NOT NULL,
  `status_id` int(11) NOT NULL,
  `registered_by_user_id` int(11) DEFAULT NULL,
  `notes` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `violations`
--

INSERT INTO `violations` (`id`, `vehicle_number`, `violation_type_id`, `location`, `violation_date`, `violation_time`, `fine_amount`, `status_id`, `registered_by_user_id`, `notes`, `created_at`) VALUES
(1, 'ADS-732', 4, 'Ponce St.', '2025-12-16', '22:59:00', 200.00, 3, 1, NULL, '2025-12-16 14:59:50'),
(2, 'DSA-123', 4, 'Juacinto St.', '2025-12-17', '00:16:00', 200.00, 4, 6, NULL, '2025-12-16 16:17:08'),
(3, 'KJA-675', 6, 'Mac Arthur Highway', '2025-12-17', '00:17:00', 150.00, 3, 6, NULL, '2025-12-16 16:17:32'),
(4, 'RSA-127', 7, 'Sandawa Highway', '2025-12-17', '00:17:00', 325.00, 3, 12, NULL, '2025-12-16 16:18:23'),
(5, 'AHJ-861', 1, 'Magallanes St.', '2025-12-17', '00:18:00', 300.00, 4, 12, NULL, '2025-12-16 16:18:54'),
(6, 'GSA-921', 5, 'San Pedro St.', '2025-12-17', '00:18:00', 120.00, 3, 12, NULL, '2025-12-16 16:19:50'),
(7, 'HAV-613', 2, 'Roxas St.', '2025-12-17', '00:20:00', 240.00, 4, 13, NULL, '2025-12-16 16:20:45'),
(8, 'LKA-864', 5, 'Downtown St.', '2025-12-17', '00:21:00', 120.00, 3, 14, NULL, '2025-12-16 16:22:05'),
(9, 'HSA-217', 3, 'Juacinto St.', '2025-12-17', '19:22:00', 200.00, 3, 1, NULL, '2025-12-17 11:23:17'),
(10, 'JAG-132', 5, 'Downtown', '2025-12-17', '19:28:00', 300.00, 4, 6, NULL, '2025-12-17 11:29:41'),
(11, 'SAH-237', 3, 'Ponce St.', '2025-12-18', '13:31:00', 200.00, 4, 1, NULL, '2025-12-18 05:54:56'),
(12, 'JGH-126', 2, 'Ecoland Phase 1', '2025-12-19', '00:32:00', 200.00, 3, 1, NULL, '2025-12-18 16:33:07'),
(16, 'POK-981', 1, 'Matine Crossing', '2025-12-19', '04:08:00', 200.00, 3, 1, NULL, '2025-12-18 20:08:35'),
(17, 'AKS-218', 4, 'Matina Crossing', '2025-12-19', '04:10:00', 200.00, 3, 6, NULL, '2025-12-18 20:11:07'),
(18, 'ABS-271', 5, 'Ecoland Phase 2', '2025-12-19', '15:18:00', 200.00, 4, 6, NULL, '2025-12-19 07:18:44');

-- --------------------------------------------------------

--
-- Table structure for table `violation_types`
--

CREATE TABLE `violation_types` (
  `id` int(11) NOT NULL,
  `violation_name` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `violation_types`
--

INSERT INTO `violation_types` (`id`, `violation_name`) VALUES
(2, 'D.U.I'),
(6, 'Illegal Parking'),
(4, 'No Seatbelt'),
(7, 'Others'),
(1, 'Reckless Driving'),
(5, 'Running Red Lights'),
(3, 'Speeding');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `activity_logs`
--
ALTER TABLE `activity_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `status`
--
ALTER TABLE `status`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `status_name` (`status_name`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`),
  ADD KEY `status_id` (`status_id`);

--
-- Indexes for table `violations`
--
ALTER TABLE `violations`
  ADD PRIMARY KEY (`id`),
  ADD KEY `violation_type_id` (`violation_type_id`),
  ADD KEY `status_id` (`status_id`),
  ADD KEY `registered_by_user_id` (`registered_by_user_id`);

--
-- Indexes for table `violation_types`
--
ALTER TABLE `violation_types`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `violation_name` (`violation_name`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `activity_logs`
--
ALTER TABLE `activity_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=29;

--
-- AUTO_INCREMENT for table `status`
--
ALTER TABLE `status`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=767;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=199;

--
-- AUTO_INCREMENT for table `violations`
--
ALTER TABLE `violations`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT for table `violation_types`
--
ALTER TABLE `violation_types`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=1340;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `activity_logs`
--
ALTER TABLE `activity_logs`
  ADD CONSTRAINT `activity_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Constraints for table `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `users_ibfk_1` FOREIGN KEY (`status_id`) REFERENCES `status` (`id`);

--
-- Constraints for table `violations`
--
ALTER TABLE `violations`
  ADD CONSTRAINT `violations_ibfk_1` FOREIGN KEY (`violation_type_id`) REFERENCES `violation_types` (`id`),
  ADD CONSTRAINT `violations_ibfk_2` FOREIGN KEY (`status_id`) REFERENCES `status` (`id`),
  ADD CONSTRAINT `violations_ibfk_3` FOREIGN KEY (`registered_by_user_id`) REFERENCES `users` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
