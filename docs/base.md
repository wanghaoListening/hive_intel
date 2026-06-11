# 俄罗斯主流电商平台网址与 API 文档

| 平台 | 电商网站 | 卖家后台 | API 文档 |
|--------|--------|--------|--------|
| Ozon | https://www.ozon.ru | https://seller.ozon.ru | https://docs.ozon.com/api/seller |
| Wildberries (WB) | https://www.wildberries.ru | https://seller.wildberries.ru | https://dev.wildberries.ru |
| Yandex Market | https://market.yandex.ru | https://partner.market.yandex.ru | https://yandex.ru/dev/market/partner-api |
| Megamarket | https://megamarket.ru | https://partner.sbermegamarket.ru | https://developers.sber.ru/docs/ru/sbermegamarket |
| KazanExpress (Magnit Market) | https://magnit.market | https://seller.magnit.market | https://seller.magnit.market/docs |
| AliExpress Russia（已大幅缩减） | https://aliexpress.ru | https://seller.aliexpress.ru | https://open.aliexpress.com |

---

# API 能力对比

| 功能 | Ozon | Wildberries | Yandex Market |
|--------|--------|--------|--------|
| 商品上传 | ✅ | ✅ | ✅ |
| 商品编辑 | ✅ | ✅ | ✅ |
| 商品批量导入 | ✅ | ✅ | ✅ |
| 类目查询 | ✅ | ✅ | ✅ |
| 属性查询 | ✅ | ✅ | ✅ |
| 库存同步 | ✅ | ✅ | ✅ |
| 价格同步 | ✅ | ✅ | ✅ |
| 订单查询 | ✅ | ✅ | ✅ |
| 发货管理 | ✅ | ✅ | ✅ |
| 物流跟踪 | ✅ | 部分支持 | ✅ |
| 退货管理 | ✅ | ✅ | ✅ |
| 财务数据 | ✅ | ✅ | ✅ |
| 广告数据 | ✅ | ✅ | 部分支持 |
| 搜索词分析 | 部分支持 | ❌ | 部分支持 |
| 销售分析 | ✅ | ✅ | ✅ |
| 买家评价 | ✅ | ✅ | ✅ |
| 店铺管理 | ✅ | ✅ | ✅ |

---

# API 认证方式

| 平台 | 认证方式 |
|--------|--------|
| Ozon | Client ID + API Key |
| Wildberries | API Token |
| Yandex Market | OAuth Token |
| Megamarket | OAuth2 |
| Magnit Market | API Token |

---

# 推荐优先接入顺序

| 优先级 | 平台 | 原因 |
|--------|--------|--------|
| 1 | Ozon | API 最完善，卖家数量最多 |
| 2 | Wildberries | 流量最大，订单量最高 |
| 3 | Yandex Market | 高客单价用户较多 |
| 4 | Megamarket | 增长较快 |
| 5 | Magnit Market | 新兴平台 |

---

# 适合 SaaS 系统的核心模块

## 商品中心

- 商品上传
- 商品编辑
- 商品批量导入
- SKU管理
- 图片管理
- 属性映射

## 店铺中心

- 店铺授权
- Token管理
- 店铺配置

## 订单中心

- 订单同步
- 发货管理
- 物流管理
- 退货管理

## 库存中心

- 库存同步
- 库存预警
- 多仓管理

## 数据分析中心

- 销售分析
- 利润分析
- 广告分析
- 搜索词分析

## AI能力中心

- AI选品
- AI商品翻译
- AI标题生成
- AI属性填写
- AI图片生成
- AI客服

---

# 官方地址汇总

## Ozon

商城：
https://www.ozon.ru

卖家后台：
https://seller.ozon.ru

API：
https://docs.ozon.com/api/seller

---

## Wildberries

商城：
https://www.wildberries.ru

卖家后台：
https://seller.wildberries.ru

API：
https://dev.wildberries.ru

---

## Yandex Market

商城：
https://market.yandex.ru

卖家后台：
https://partner.market.yandex.ru

API：
https://yandex.ru/dev/market/partner-api

---