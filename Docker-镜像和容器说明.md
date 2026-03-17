# Docker 镜像和容器说明

## 基本概念

### 1. **Docker 镜像（Image）**
- 镜像是一个**只读的模板**，包含了运行应用所需的所有内容（代码、依赖、系统库等）
- 镜像类似于"安装包"，是静态的、不可变的
- 镜像通过 `Dockerfile` 构建生成

### 2. **Docker 容器（Container）**
- 容器是镜像的**运行实例**，是动态的、可运行的
- 容器基于镜像创建，可以启动、停止、删除
- 一个镜像可以创建多个容器

## 什么时候需要重建镜像？

### ✅ **需要重建镜像的情况：**

1. **修改了 Dockerfile**
   - 例如：添加新的系统依赖、修改环境变量、更改安装步骤
   - 命令：`docker compose build backend`

2. **修改了构建上下文中的文件，且这些文件在构建时被复制到镜像中**
   - 例如：修改了 `requirements.txt`（Python依赖）
   - 例如：修改了应用代码，但代码是在构建时通过 `COPY . .` 复制到镜像的
   - 命令：`docker compose build backend`

3. **需要更新镜像中的系统软件或驱动**
   - 例如：需要安装新的系统库、更新 ODBC 驱动等
   - 命令：`docker compose build backend`

### ❌ **不需要重建镜像的情况：**

1. **只修改了应用代码，且代码通过 Volume 挂载**
   - 如果代码目录通过 `volumes` 挂载到容器，修改代码后只需重启容器
   - 命令：`docker compose restart backend`

2. **只修改了环境变量**
   - 如果环境变量在 `docker-compose.yml` 中配置，修改后只需重启容器
   - 命令：`docker compose restart backend`

3. **只修改了配置文件（通过 Volume 挂载）**
   - 如果配置文件通过 Volume 挂载，修改后只需重启容器
   - 命令：`docker compose restart backend`

## 当前项目的情况

### 代码修改的处理方式

查看 `docker-compose.yml`：

```yaml
volumes:
  - ./backend/uploads:/app/uploads
  - ./backend/assets:/app/assets
  - ./backend/logs:/app/logs
```

**当前配置：**
- ✅ `uploads/`、`assets/`、`logs/` 目录通过 Volume 挂载
- ❌ **应用代码（`app/` 目录）没有通过 Volume 挂载**

**这意味着：**
- 如果修改了后端代码（如 `app/` 目录下的 Python 文件），需要**重建镜像**才能生效
- 因为代码是在构建时通过 `COPY . .` 复制到镜像中的

### 两种方案对比

#### 方案1：代码在镜像中（当前方式）
- **优点**：镜像包含完整应用，部署简单
- **缺点**：代码修改需要重建镜像（耗时）
- **适用**：生产环境、代码稳定后

#### 方案2：代码通过 Volume 挂载（开发方式）
- **优点**：代码修改后只需重启容器（快速）
- **缺点**：需要确保容器内有正确的依赖
- **适用**：开发环境、频繁修改代码

## 实际操作示例

### 场景1：修改了 Python 代码（如 `app/api/staff.py`）

**当前方式（代码在镜像中）：**
```bash
# 需要重建镜像
docker compose build backend
docker compose up -d backend
```

**如果改为 Volume 挂载：**
```yaml
volumes:
  - ./backend:/app  # 挂载整个后端目录
```
```bash
# 只需重启容器
docker compose restart backend
```

### 场景2：修改了 `requirements.txt`

**必须重建镜像：**
```bash
docker compose build backend
docker compose up -d backend
```

### 场景3：修改了 Dockerfile（如添加 ODBC 驱动安装步骤）

**必须重建镜像：**
```bash
docker compose build backend
docker compose up -d backend
```

## 关于 ODBC 驱动

### 当前情况
- ODBC 驱动是在**运行中的容器内手动安装**的
- 如果容器被删除重建，驱动会丢失

### 解决方案

#### 方案1：在 Dockerfile 中安装（推荐）
- 修改 Dockerfile，添加驱动安装步骤
- 重建镜像时自动安装
- **优点**：持久化，每次构建都有驱动
- **缺点**：需要网络连接或本地驱动包

#### 方案2：使用 Volume 挂载驱动目录
- 将驱动安装到挂载的目录
- **不推荐**：驱动需要安装到系统目录

#### 方案3：创建包含驱动的基础镜像
- 先构建一个包含驱动的基础镜像
- 应用镜像基于此基础镜像构建
- **优点**：驱动只需安装一次
- **缺点**：需要维护基础镜像

## 总结

### 重建镜像 vs 重启容器

| 操作 | 命令 | 耗时 | 适用场景 |
|------|------|------|----------|
| **重建镜像** | `docker compose build` | 几分钟 | Dockerfile 修改、依赖变更、代码在镜像中 |
| **重启容器** | `docker compose restart` | 几秒 | 环境变量修改、Volume 挂载的文件修改 |

### 判断是否需要重建镜像

**问自己：**
1. 修改的内容是否在 Dockerfile 的 `COPY` 或 `RUN` 步骤中？
2. 修改的内容是否在构建时被复制到镜像中？
3. 如果答案是"是"，则需要重建镜像

**当前项目：**
- 修改 Python 代码 → **需要重建镜像**（代码在镜像中）
- 修改 `requirements.txt` → **需要重建镜像**（依赖在构建时安装）
- 修改 Dockerfile → **需要重建镜像**（镜像定义改变）
- 修改环境变量 → **只需重启容器**（在 docker-compose.yml 中）
- 修改 Volume 挂载的文件 → **只需重启容器**（如 uploads、logs）


