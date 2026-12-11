package config

import (
	"testing"

	"github.com/google/go-containerregistry/pkg/name"
	"github.com/stretchr/testify/require"
)

func TestDockerImageName(t *testing.T) {
	require.Equal(t, "cog-foo", DockerImageName("/home/joe/foo"))
	require.Equal(t, "cog-foo", DockerImageName("/home/joe/Foo"))
	require.Equal(t, "cog-foo", DockerImageName("/home/joe/cog-foo"))
	require.Equal(t, "cog-my-great-model", DockerImageName("/home/joe/my great model"))
	require.Equal(t, 30, len(DockerImageName("/home/joe/verylongverylongverylongverylongverylongverylongverylong")))
}

func TestDockerImageNameIsValidReference(t *testing.T) {
	tests := []struct {
		projectDir string
		want       string
	}{
		{"/home/joe/stable-diffusion-xl-turbo-model", "cog-stable-diffusion-xl-turbo"},
		{"/home/joe/model-", "cog-model"},
		{"/home/joe/my model ", "cog-my-model"},
		{"/home/joe/___", "cog"},
	}
	for _, tt := range tests {
		t.Run(tt.projectDir, func(t *testing.T) {
			got := DockerImageName(tt.projectDir)
			require.Equal(t, tt.want, got)
			_, err := name.NewRepository(got)
			require.NoError(t, err)
		})
	}
}
