# 把健身动作小程序上传到 GitHub

本教程针对本机环境（Windows + PowerShell + git 2.53）和你这个项目的实际结构编写，照着做即可。

---

## 零、先决定传什么（重要）

你的项目目录 `C:\Users\111\CodeBuddy\20261201110819` 总共 **308MB**，但里面混着一个素材源仓库：

| 目录 | 体积 | 是否需要上传 |
|---|---|---|
| `miniprogram/` | 18.1MB | **要传**，这是小程序全部代码和数据 |
| `tools/` | 50KB | 建议传，构建脚本 |
| `project.config.json` / `project.private.config.json` | 几 KB | 要传，项目配置 |
| `assets-source/` | 290MB | **不要传**，见下 |
| `_source/` | 空 | 不用传 |

**为什么排除 `assets-source/`？**

1. 它是之前下载的 exercises-dataset 素材源的完整克隆，内部自带一个 `.git` 目录，其中有个 **123.78MB 的 pack 文件**——GitHub 单文件上限是 100MB，传上去必然失败。
2. 小程序运行时根本用不到它。真正被 `miniprogram/app.js` 引用的是 `miniprogram/data/exercises.js`（0.67MB），已经包含全部 1324 条动作数据。
3. 1324 张缩略图已在 `miniprogram/assets/thumb/`（0.8MB），也用不到原始大图。

> 如果以后确实需要把素材也放上 GitHub，得用 Git LFS 或拆成另一个仓库，那是另一件事。本教程先只传可运行的小程序代码。

---

## 一、准备 GitHub 账号（网页操作）

### 1. 生成访问令牌（PAT）

GitHub 从 2021 年起，**HTTPS 推送不再接受账号密码，必须用 Personal Access Token**。这步不能跳过。

1. 浏览器打开 GitHub，登录 → 右上角头像 → **Settings**
2. 左侧最底部 **Developer settings** → **Personal access tokens** → **Tokens (classic)**
3. 点 **Generate new token (classic)**
4. 填写：
   - Note：`mini-program-token`（随便起，方便认）
   - Expiration：选 `90 days` 或自定义
   - 勾选权限：**`repo`**（整个一组勾上就够了）
5. 拉到最底部点 **Generate token**
6. **立即复制那串 `ghp_` 开头的令牌并保存好**——它只显示这一次，关掉页面就再也看不到了

### 2. 新建仓库

1. GitHub 右上角 **+** → **New repository**
2. Repository name 填 `fitness-miniprogram`（名字随意，记住它）
3. Description 可填「健身动作小程序」
4. 选 **Private**（私有，免费；代码不公开）
5. **不要勾选** "Add a README file"、".gitignore"、"license" 三个选项——本地已有文件，勾了会产生冲突
6. 点 **Create repository**
7. 创建后页面上会出现一段 HTTPS 地址，形如：
   `https://github.com/你的用户名/fitness-miniprogram.git`
   复制备用

---

## 二、本地初始化并提交（PowerShell）

### 1. 配置 git 身份

你的机器目前没配置用户名和邮箱，先设置（换成你自己的 GitHub 用户名和注册邮箱）：

```powershell
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub注册邮箱"
```

验证：

```powershell
git config --global user.name
git config --global user.email
```

### 2. 进入项目目录并初始化

```powershell
cd C:\Users\111\CodeBuddy\20261201110819
git init
```

> 注意：`git init` 后默认分支可能叫 `master`，后面第 5 步会统一改成 `main`。

### 3. 创建 .gitignore

在同一个目录下创建 `.gitignore` 文件，内容如下（直接复制保存）：

```gitignore
# 素材源（含嵌套 .git 和超 100MB 的大文件，禁止上传）
assets-source/
_source/

# Python 缓存
__pycache__/
*.pyc

# 编辑器与系统文件
.vscode/
.idea/
.DS_Store
Thumbs.db

# 日志
*.log
```

保存后确认一下生效：

```powershell
git status --short | Select-Object -First 20
```

如果列表里**没有** `assets-source/`，说明排除成功。

### 4. 添加文件并提交

```powershell
git add .
git commit -m "initial commit: fitness mini program"
```

如果 `git add .` 卡住或提示大文件，先执行 `git status` 看是不是 `.gitignore` 没写对。

可以先估算一下将要提交的体积：

```powershell
git count-objects -vH
```

正常应该在 **20MB 左右**。如果看到几百 MB，说明 `assets-source/` 没排除干净。

### 5. 关联远程仓库并推送

把地址换成第一步复制的那个：

```powershell
git branch -M main
git remote add origin https://github.com/你的用户名/fitness-miniprogram.git
git push -u origin main
```

执行 `git push` 时会弹出认证窗口（Git Credential Manager）：
- 用户名：填你的 **GitHub 用户名**
- 密码：填第一步生成的 **PAT**（`ghp_` 开头那串），**不是 GitHub 登录密码**

成功后会显示类似：

```
分支 'main' 设置为跟踪来自 'origin' 的远程分支 'main'
```

去 GitHub 仓库页面刷新，就能看到文件了。

---

## 三、常见问题排查

### 1. push 报网络错误 / 超时

你本机有代理 `http://127.0.0.1:11973`。如果推送失败，给**当前仓库**单独设置代理（不要设全局，以免影响其他项目）：

```powershell
cd C:\Users\111\CodeBuddy\20261201110819
git config --local http.proxy http://127.0.0.1:11973
git config --local https.proxy http://127.0.0.1:11973
git push -u origin main
```

前提：代理软件（如 Clash / V2Ray）正在运行。如果不用代理反而能通，就删掉：

```powershell
git config --local --unset http.proxy
git config --local --unset https.proxy
```

### 2. 认证一直失败

- 确认用的是 **PAT** 而不是账号密码
- PAT 是否过期、是否勾了 `repo` 权限
- Windows 凭据管理器可能缓存了旧密码。打开「控制面板 → 凭据管理器 → Windows 凭据」，删除 `git:https://github.com` 相关条目，重新推送

### 3. 提示文件超过 100MB

说明 `assets-source/` 还是被加进去了。彻底清理：

```powershell
git rm -r --cached assets-source
git commit -m "remove asset source"
git push
```

如果已经提交过且历史里含大文件，需要重写历史（较麻烦），最省事的做法是删掉本地 `.git` 目录从头按本教程重来：

```powershell
Remove-Item -LiteralPath .git -Recurse -Force
```

然后重新执行第二步的第 2 步 `git init` 及后续步骤。

### 4. 想改仓库名或换地址

```powershell
git remote set-url origin https://github.com/你的用户名/新仓库名.git
```

---

## 四、以后每次更新代码

改动代码后，只需三条命令：

```powershell
cd C:\Users\111\CodeBuddy\20261201110819
git add .
git commit -m "说明这次改了什么"
git push
```

---

## 五、与你微信开发者工具上传的关系

上传到 GitHub **只是代码备份/版本管理**，和小程序发布是两回事：

- GitHub：存代码，方便备份和回滚
- 微信开发者工具「上传」：把代码传到微信公众平台，才能设体验版、提交审核、发布

两件事独立，互不干扰。你之前遇到的 AppID 问题，跟 GitHub 上传没有关系。
