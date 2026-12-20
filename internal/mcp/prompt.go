package mcp

import (
	"context"
	"fmt"

	sdk "github.com/modelcontextprotocol/go-sdk/mcp"
)

// setupProjectText is the setup-project prompt body. It encodes the flow the
// docs give: profile, propose, wait for the human, install. The prompt cannot
// enforce the gate, so it states it twice, before and after the install step.
const setupProjectText = `Profile the project at %[1]s and propose the skills to install.

1. Call project_profile with path %[1]q.
2. Present the proposed skills and bundles to the user, each with why it applies.
3. Wait for the user to approve, drop or add skills. Do not install anything yet.
4. Call install_skills with the approved names only.

The install in step 4 is a write: it runs only after the user's approval in step 3.`

// registerSetupPrompt adds the one multi-step prompt of the server.
func registerSetupPrompt(srv *sdk.Server) {
	srv.AddPrompt(&sdk.Prompt{
		Name:        "setup-project",
		Title:       "Set up a project",
		Description: "Profile a project, propose its skills, and install only what the user approves.",
		Arguments: []*sdk.PromptArgument{{
			Name:        "path",
			Description: "Project directory. Defaults to the current directory.",
			Required:    false,
		}},
	}, func(_ context.Context, req *sdk.GetPromptRequest) (*sdk.GetPromptResult, error) {
		path := req.Params.Arguments["path"]
		if path == "" {
			path = "."
		}
		return &sdk.GetPromptResult{
			Description: "Profile, propose, and install after approval.",
			Messages: []*sdk.PromptMessage{{
				Role:    "user",
				Content: &sdk.TextContent{Text: fmt.Sprintf(setupProjectText, path)},
			}},
		}, nil
	})
}
