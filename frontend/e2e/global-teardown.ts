import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const repositoryRoot = fileURLToPath(new URL("../../", import.meta.url));

export default function globalTeardown(): void {
  if (process.env.E2E_KEEP_STACK === "1") {
    return;
  }

  execFileSync("docker", ["compose", "down", "--remove-orphans"], {
    cwd: repositoryRoot,
    stdio: "inherit",
  });
}
