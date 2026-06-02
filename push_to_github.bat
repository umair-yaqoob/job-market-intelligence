@echo off
cd /d "D:\MEGA\Apply for International Jobs\Claude\International Job Search\Projects\job-market-intelligence"
echo Cleaning up any broken .git folder...
rd /s /q ".git" 2>nul
echo Initialising git...
git init
git config user.name "umair-yaqoob"
git config user.email "umairyaqoobm@gmail.com"
git add .
git commit -m "Initial commit: job market intelligence pipeline"
git branch -M main
git remote add origin https://github.com/umair-yaqoob/job-market-intelligence.git
git push -u origin main --force
pause
