import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface MarkdownNode {
  type: string;
  value?: string;
  url?: string;
  children?: MarkdownNode[];
}

interface CitationMarkdownProps {
  answer: string;
  citationIds: string[];
  onCitationClick: (citationId: string) => void;
}

const CITATION_PREFIX = "#datadoc-citation-";

function transformCitations(
  node: MarkdownNode,
  validIds: Set<string>,
): void {
  if (
    !node.children ||
    node.type === "link" ||
    node.type === "linkReference" ||
    node.type === "code" ||
    node.type === "inlineCode"
  ) {
    return;
  }

  node.children = node.children.flatMap((child) => {
    if (
      child.type !== "text" ||
      typeof child.value !== "string"
    ) {
      transformCitations(child, validIds);
      return [child];
    }

    const parts = child.value.split(/(\[S\d+\])/g);

    return parts
      .filter(Boolean)
      .map((part): MarkdownNode => {
        const match = /^\[(S\d+)\]$/.exec(part);

        if (match && validIds.has(match[1])) {
          return {
            type: "link",
            url: `${CITATION_PREFIX}${match[1]}`,
            children: [
              {
                type: "text",
                value: part,
              },
            ],
          };
        }

        return {
          type: "text",
          value: part,
        };
      });
  });
}

function remarkCitations(options: {
  citationIds: string[];
}) {
  const validIds = new Set(options.citationIds);

  return (tree: MarkdownNode) => {
    transformCitations(tree, validIds);
  };
}

export function CitationMarkdown({
  answer,
  citationIds,
  onCitationClick,
}: CitationMarkdownProps) {
  return (
    <div className="research-markdown">
      <ReactMarkdown
        skipHtml
        remarkPlugins={[
          remarkGfm,
          [remarkCitations, { citationIds }],
        ]}
        components={{
          a: ({ href, children }) => {
            if (href?.startsWith(CITATION_PREFIX)) {
              const citationId = href.slice(
                CITATION_PREFIX.length,
              );

              if (citationIds.includes(citationId)) {
                return (
                  <button
                    type="button"
                    className="inline rounded px-1 font-semibold text-citation hover:underline focus-visible:outline-2 focus-visible:outline-primary"
                    aria-label={`View supporting passage ${citationId}`}
                    onClick={() =>
                      onCitationClick(citationId)
                    }
                  >
                    {children}
                  </button>
                );
              }
            }

            return (
              <a
                href={href}
                target="_blank"
                rel="noopener noreferrer"
              >
                {children}
              </a>
            );
          },

          img: ({ alt }) => (
            <span>{alt ?? "Image omitted"}</span>
          ),
        }}
      >
        {answer}
      </ReactMarkdown>
    </div>
  );
}