## 1. 架构设计

```mermaid
graph TD
    A["前端 HTML+CSS+JS"] -->|"HTTP 请求"| B["后端 FastAPI"]
    B -->|"SQL 操作"| C["SQLite 数据库"]
    C -->|"查询结果"| B
    B -->|"JSON 响应"| A
```

前后端分离架构，前端通过 REST API 与后端通信，后端操作 SQLite 数据库实现数据持久化。

## 2. 技术说明
- **前端**：原生 HTML5 + CSS3 + JavaScript（ES6+）
- **后端**：Python FastAPI + Uvicorn
- **数据库**：SQLite3（文件级数据库，无需额外服务）
- **跨域处理**：FastAPI 中间件配置 CORS，允许前端访问
- **图标**：Lucide Icons（CDN 引入）

## 3. 路由定义
| 路由 | 用途 |
|-----|------|
| / | 唯一的备忘录管理页面（由 FastAPI 直接返回 HTML） |

## 4. API 定义

### 4.1 数据模型
```typescript
interface Memo {
  id: number;            // 自增主键
  title: string;         // 备忘录标题
  content: string;       // 备忘录内容
  created_at: string;    // 创建时间 ISO 格式
  updated_at: string;    // 更新时间 ISO 格式
}
```

### 4.2 API 端点
| 方法 | 路径 | 请求体 | 响应 | 说明 |
|------|------|--------|------|------|
| GET | /api/memos | - | Memo[] | 获取所有备忘录 |
| POST | /api/memos | {title, content} | Memo | 新增备忘录 |
| PUT | /api/memos/{id} | {title?, content?} | Memo | 更新备忘录 |
| DELETE | /api/memos/{id} | - | {detail} | 删除备忘录 |

## 5. 服务器架构图

```mermaid
graph LR
    A["FastAPI 路由层"] --> B["业务逻辑层"]
    B --> C["数据访问层"]
    C --> D["SQLite 数据库"]
```

## 6. 数据模型

### 6.1 ER 图
```mermaid
erDiagram
    MEMO {
        int id PK
        string title
        string content
        string created_at
        string updated_at
    }
```

### 6.2 DDL
```sql
CREATE TABLE IF NOT EXISTS memos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL DEFAULT '',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
