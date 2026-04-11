import React from "react";

interface VerticalLayoutProps {
  data?: any;
  generations?: any[][];
}

function extractGenerations(data: any): any[][] {
  if (!data) return [];
  if (data.generations) {
    return data.generations.map((g: any) => g.members || []);
  }
  if (data.nodes) {
    const genMap = new Map<number, any[]>();
    data.nodes.forEach((n: any) => {
      const gen = n.generation || 1;
      if (!genMap.has(gen)) genMap.set(gen, []);
      genMap.get(gen)!.push(n);
    });
    return Array.from(genMap.entries())
      .sort(([a], [b]) => a - b)
      .map(([, members]) => members);
  }
  return [];
}

const VerticalLayout: React.FC<VerticalLayoutProps> = ({ data, generations: generationsProp }) => {
  const generations = generationsProp || extractGenerations(data);
  return (
    <div style={{ padding: "20px", overflowX: "auto" }}>
      {generations.map((generation, genIndex) => (
        <div
          key={`gen-${genIndex}`}
          style={{
            display: "flex",
            marginBottom: "20px",
            borderLeft: `2px solid ${genIndex === 0 ? "#1890ff" : "#d9d9d9"}`,
          }}
        >
          <div
            style={{
              minWidth: "150px",
              padding: "10px",
              backgroundColor: "#f5f5f5",
              border: "1px solid #e8e8e8",
            }}
          >
            <strong>第 {genIndex + 1} 代</strong>
          </div>

          <div style={{ display: "flex", gap: "10px", flex: 1 }}>
            {generation.map((member) => (
              <div
                key={member.id}
                style={{
                  padding: "8px",
                  border: "1px solid #e8e8e8",
                  borderRadius: "4px",
                  backgroundColor: "#ffffff",
                  minWidth: "120px",
                }}
              >
                <div style={{ marginBottom: "5px" }}>
                  <strong>{member.name}</strong>
                </div>
                <div style={{ fontSize: "12px", color: "#666" }}>
                  {member.gender === "male" ? "♂" : "♀"}
                  {member.birth_date && ` ${member.birth_date}`}
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
};

export default VerticalLayout;
