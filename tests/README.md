# Checks

These open the page in a real browser, visit every address, use every lens at desktop and phone size, press Reset, and then press things in a random but repeatable order. They look for script errors, broken numbers, content wider than the screen, and a view that does not reset. The page itself needs none of this.

    cd tests
    npm install
    npx playwright install chromium
    npm test

It takes well under a minute and ends with a line such as `198 passed, 0 failed`. The count grows as checks are added.

- `CHROMIUM=/path/to/chrome npm test` uses a browser you already have.
- `SHOTS=/some/folder npm test` also saves a picture of every view at both sizes. Look at them after a layout change: the checks cannot tell when labels collide or something looks wrong.

They do not check the figures. The build scripts in `data/` do that, and stop when totals do not match their source.
