{
  name: "chromium",
  use: {
    ...devices["Desktop Firefox"],
    launchOptions: {
      executablePath: "/usr/bin/firefox",
    },
  },
},
