module.exports = {
  apps: [
    {
      name: "lemonbot",
      script: "main.py",
      cwd: "./lemon-bot",
      interpreter: "python3",
      env: {
        PYTHONUNBUFFERED: "1",
      },
    },
  ],
};
