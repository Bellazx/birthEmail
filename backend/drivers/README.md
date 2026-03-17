# ODBC Driver 安装包目录

此目录用于存放 ODBC Driver 17 for SQL Server 的安装包。

## 文件说明

- `msodbcsql17.deb`: Microsoft ODBC Driver 17 for SQL Server 的 Debian 安装包

## 获取安装包

如果本地没有安装包，可以从以下地址下载：

```bash
# 下载地址
https://packages.microsoft.com/debian/11/prod/pool/main/m/msodbcsql17/msodbcsql17_17.10.2.1-1_amd64.deb

# 下载命令
curl -L -o msodbcsql17.deb 'https://packages.microsoft.com/debian/11/prod/pool/main/m/msodbcsql17/msodbcsql17_17.10.2.1-1_amd64.deb'
```

## Docker 构建说明

Dockerfile 会优先使用此目录中的本地安装包，如果不存在则尝试从网络下载。

这样可以：
1. 避免网络问题导致的构建失败
2. 加快构建速度
3. 确保构建的可重复性

## 注意事项

- 此文件较大（约 773KB），建议添加到 `.gitignore` 或使用 Git LFS
- 如果使用 Git，可以考虑将驱动包存储在外部位置，构建时再复制进来


