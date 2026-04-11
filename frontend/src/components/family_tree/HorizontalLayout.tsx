import React from "react";

interface HorizontalLayoutProps {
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

const HorizontalLayout: React.FC<HorizontalLayoutProps> = ({ data, generations: generationsProp }) => {
  const generations = generationsProp || extractGenerations(data);
  return (
    <div style={{ padding: "20px", overflowX: "auto" }}>
      {generations.map((generation, genIndex) => (
        <div
          key={`gen-${genIndex}`}
          style={{
            display: "flex",
            flexDirection: genIndex % 2 === 0 ? "row" : "row-reverse",
            marginBottom: "10px",
          }}
        >
          {generation.map((member, memberIndex) => (
            <div
              key={member.id}
              style={{
                padding: "8px",
                border: "1px solid #e8e8e8",
                borderRadius: "4px",
                backgroundColor: "#ffffff",
                minWidth: "150px",
                margin: "0 10px",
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
      ))}
    </div>
  );
};

export default HorizontalLayout;
