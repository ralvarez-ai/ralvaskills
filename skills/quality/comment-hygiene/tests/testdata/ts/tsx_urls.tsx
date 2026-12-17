// one
// two
// three
// four

export const url = "https://example.com/a//b";

// biome-ignore lint/a11y/useKeyWithClickEvents: a long explanation that goes past one hundred characters to make sure the directive is skipped
export const Link = () => <a href={url}>https://example.com/not/a/comment</a>;
