import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const repositoryRoot = fileURLToPath(new URL("../../", import.meta.url));

export default function globalSetup(): void {
  execFileSync("docker", ["compose", "up", "-d", "--build", "--wait"], {
    cwd: repositoryRoot,
    stdio: "inherit",
    timeout: 600_000,
  });
}
