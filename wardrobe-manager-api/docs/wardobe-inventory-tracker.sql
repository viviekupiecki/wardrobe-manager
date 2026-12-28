CREATE TABLE `categories` (
  `id` integer PRIMARY KEY,
  `name` varchar(255) UNIQUE NOT NULL,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `wardrobe_items` (
  `item_id` integer PRIMARY KEY,
  `item` varchar(255) NOT NULL,
  `category_id` integer NOT NULL,
  `brand` varchar(255),
  `material` varchar(255),
  `primary_color` varchar(255),
  `size` varchar(255),
  `link` varchar(255),
  `notes` text,
  `lifecycle` varchar(255) NOT NULL DEFAULT 'OWNED',
  `lifecycle_updated_at` timestamp,
  `owner_id` integer NOT NULL,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `wardrobe_item_lifecycles` (
  `lifecycle` varchar(255) UNIQUE NOT NULL,
  `notes` text,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `seasons` (
  `id` integer PRIMARY KEY,
  `name` varchar(255) UNIQUE NOT NULL,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `wardrobe_item_seasons` (
  `wardrobe_item_id` integer NOT NULL,
  `season_id` integer NOT NULL,
  PRIMARY KEY (`wardrobe_item_id`, `season_id`)
);

CREATE TABLE `outfits` (
  `outfit_id` integer PRIMARY KEY,
  `name` varchar(255) NOT NULL,
  `lifecycle` varchar(255) NOT NULL DEFAULT 'DRAFT',
  `occasion` varchar(255) NOT NULL,
  `notes` text,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `outfit_lifecycles` (
  `lifecycle` varchar(255) PRIMARY KEY NOT NULL
);

CREATE TABLE `occasions` (
  `slug` varchar(255) PRIMARY KEY NOT NULL,
  `display_name` varchar(255),
  `description` text,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `outfit_items` (
  `outfit_id` integer NOT NULL,
  `wardrobe_item_id` integer NOT NULL,
  `notes` text,
  `created_at` timestamp,
  `updated_at` timestamp,
  PRIMARY KEY (`outfit_id`, `wardrobe_item_id`)
);

CREATE TABLE `wardrobe_apparel_listings` (
  `id` integer PRIMARY KEY NOT NULL,
  `wardrobe_item_id` integer NOT NULL,
  `platform` varchar(255),
  `status` varchar(255) NOT NULL DEFAULT 'DRAFT',
  `listing_url` varchar(255),
  `listed_at` timestamp,
  `asking_price` decimal(10,2),
  `sold_at` timestamp,
  `sold_price` decimal(10,2),
  `currency` varchar(3),
  `owner_id` integer NOT NULL,
  `created_at` timestamp,
  `updated_at` timestamp
);

CREATE TABLE `apparel_listing_lifecycles` (
  `lifecycle` varchar(255) UNIQUE PRIMARY KEY NOT NULL
);

CREATE TABLE `owners` (
  `id` integer PRIMARY KEY NOT NULL,
  `first_name` varchar(255),
  `last_name` varchar(255),
  `email` varchar(255),
  `username` varchar(255)
);

ALTER TABLE `wardrobe_items` ADD FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`);

ALTER TABLE `wardrobe_items` ADD FOREIGN KEY (`lifecycle`) REFERENCES `wardrobe_item_lifecycles` (`lifecycle`);

ALTER TABLE `wardrobe_items` ADD FOREIGN KEY (`owner_id`) REFERENCES `owners` (`id`);

ALTER TABLE `wardrobe_item_seasons` ADD FOREIGN KEY (`wardrobe_item_id`) REFERENCES `wardrobe_items` (`item_id`);

ALTER TABLE `wardrobe_item_seasons` ADD FOREIGN KEY (`season_id`) REFERENCES `seasons` (`id`);

ALTER TABLE `outfits` ADD FOREIGN KEY (`lifecycle`) REFERENCES `outfit_lifecycles` (`lifecycle`);

ALTER TABLE `outfits` ADD FOREIGN KEY (`occasion`) REFERENCES `occasions` (`slug`);

ALTER TABLE `outfit_items` ADD FOREIGN KEY (`outfit_id`) REFERENCES `outfits` (`outfit_id`);

ALTER TABLE `outfit_items` ADD FOREIGN KEY (`wardrobe_item_id`) REFERENCES `wardrobe_items` (`item_id`);

ALTER TABLE `wardrobe_apparel_listings` ADD FOREIGN KEY (`wardrobe_item_id`) REFERENCES `wardrobe_items` (`item_id`);

ALTER TABLE `wardrobe_apparel_listings` ADD FOREIGN KEY (`status`) REFERENCES `apparel_listing_lifecycles` (`lifecycle`);

ALTER TABLE `wardrobe_apparel_listings` ADD FOREIGN KEY (`owner_id`) REFERENCES `owners` (`id`);
