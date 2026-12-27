# Setup (about 10 minutes, free)
1. Make a free account at https://github.com
2. Top right "+" -> "New repository". Name: kalshi-desk. Choose Public (free page). Click Create.
3. On the new page click "uploading an existing file". Unzip kalshi-desk.zip on your computer,
   open the folder, select EVERYTHING inside it (including the .github folder*), drag it in, click "Commit changes".
   *On Mac press Cmd+Shift+. to show hidden folders; on Windows: View -> Show -> Hidden items.
4. Settings -> Actions -> General -> Workflow permissions -> "Read and write" -> Save.
5. Actions tab -> enable workflows -> "paper-watcher" -> "Run workflow".
6. Settings -> Pages -> Source "Deploy from a branch", Branch "main", folder "/docs" -> Save.
7. A few minutes later your screen is at: https://YOUR-USERNAME.github.io/kalshi-desk/  (bookmark it)
To stop everything: delete the repo, or Actions -> paper-watcher -> "..." -> Disable workflow.
Never upload a .env file or any key.
