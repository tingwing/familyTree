import React from "react";

interface HorizontalLayoutProps {
  generations: any[][];
}

const HorizontalLayout: React.FC<HorizontalLayoutProps> = ({ generations }) => {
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
