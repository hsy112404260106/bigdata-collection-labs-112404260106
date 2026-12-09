import scrapy
from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        rows = response.xpath('//div[@class="typecont"]/span')[:10]
        for row in rows:
            item = ShiciItem()
            item["name"] = row.xpath('./a/text()').get()
            author = row.xpath('./text()').get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            item["author"] = author

            # ① 取当前诗词的相对 href，按教材方式补全站点域名。
            url = row.xpath('./a/@href').get()
            url = "http://www.bspider.top" + url

            # ② 输出详情 Request（这里不再输出缺少正文的 Item）。
            yield scrapy.Request(
                url,
                meta={"kk": item},
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        # ③ 取回这条详情请求携带的 Item。
        item = response.meta["kk"]

        # ④ string(...) 取 contson 容器及后代的完整文字，避免只读到 <br> 前半段。
        content = response.xpath("string(//div[@class='contson'])").get()
        if content is not None:
            content = content.replace("\n", "").replace(" ", "")
            item["content"] = content

        # ⑤ 三个字段在这里合并完成后，再输出一次完整 Item。
        yield item

