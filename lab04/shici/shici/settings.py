# Scrapy settings for shici project

BOT_NAME = "shici"

SPIDER_MODULES = ["shici.spiders"]
NEWSPIDER_MODULE = "shici.spiders"

ADDONS = {}

# 教材练习站沿用配置：仅用于本次课堂指定站点，不作为其他网站采集的通用设置。
ROBOTSTXT_OBEY = False

CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

LOG_LEVEL = "INFO"
FEED_EXPORT_ENCODING = "utf-8"

# ===== 第四阶段：MySQL 连接配置（课程 Docker 网络）=====
MYSQL_DB_HOST = "mysql"          # 服务名，不是 localhost
MYSQL_DB_PORT = 3306
MYSQL_DB_USER = "student"
MYSQL_DB_PASSWORD = "123456"
MYSQL_DB_NAME = "smartpark_lab"

# ===== 第四阶段：启用入库管道 =====
ITEM_PIPELINES = {
    "shici.pipelines.MySQLPipeline": 300,
}
