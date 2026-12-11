package config

import (
	"path"
	"regexp"
	"strings"
)

// DockerImageName returns the default Docker image name for images
func DockerImageName(projectDir string) string {
	prefix := "cog-"
	projectName := strings.ToLower(path.Base(projectDir))

	// Convert whitespace to dashes
	projectName = strings.ReplaceAll(projectName, " ", "-")

	// Remove anything non-alphanumeric
	reg := regexp.MustCompile(`[^a-z0-9\-]+`)
	projectName = reg.ReplaceAllString(projectName, "")

	// Limit to 30 characters (max Docker image name length)
	length := 30 - len(prefix)
	if len(projectName) > length {
		projectName = projectName[:length]
	}

	// Docker image names can't end with a separator
	projectName = strings.TrimRight(projectName, "-")
	if projectName == "" {
		return strings.TrimSuffix(prefix, "-")
	}

	if !strings.HasPrefix(projectName, prefix) {
		projectName = prefix + projectName
	}

	return projectName
}
