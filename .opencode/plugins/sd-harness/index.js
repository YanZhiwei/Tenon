import { spawn } from "node:child_process"
import { fileURLToPath } from "node:url"

const script = fileURLToPath(new URL("../../../.specify/extensions/delivery/scripts/delivery_harness.py", import.meta.url))

function runHook(payload) {
  return new Promise((resolve, reject) => {
    const child = spawn("uv", ["run", "--quiet", "--offline", "--script", script], {
      cwd: payload.workspace_cwd ?? payload.cwd,
      stdio: ["pipe", "pipe", "pipe"],
      windowsHide: true,
      timeout: 20_000,
    })
    let stdout = ""
    let stderr = ""
    child.stdout.setEncoding("utf8").on("data", (chunk) => { stdout += chunk })
    child.stderr.setEncoding("utf8").on("data", (chunk) => { stderr += chunk })
    child.on("error", reject)
    child.stdin.on("error", reject)
    child.on("close", (code) => {
      try {
        if (code !== 0) throw new Error(stderr.trim() || `Hook exited with status ${code}`)
        resolve(stdout.trim() ? JSON.parse(stdout).hookSpecificOutput : undefined)
      } catch (error) {
        reject(error)
      }
    })
    child.stdin.end(JSON.stringify(payload))
  })
}

export default {
  id: "sd-harness",
  async setup(ctx) {
    const directory = async (sessionID) => (await ctx.session.get({ sessionID })).location.directory
    await ctx.session.hook("context", async (event) => {
      try {
        const result = await runHook({ hook_event_name: "SessionStart", cwd: await directory(event.sessionID) })
        if (result?.additionalContext) event.system.push({ type: "text", text: result.additionalContext })
      } catch (error) {
        event.system.push({ type: "text", text: `SD Harness context unavailable: ${error.message}` })
      }
    })
    await ctx.tool.hook("execute.before", async (event) => {
      if (!["shell", "edit", "write"].includes(event.tool)) return
      const cwd = await directory(event.sessionID)
      const result = await runHook({
        hook_event_name: "PreToolUse",
        cwd,
        workspace_cwd: cwd,
        tool_name: event.tool,
        tool_input: event.input,
      })
      if (result?.permissionDecision === "deny") throw new Error(result.permissionDecisionReason)
    })
  },
}
