import React from "react";
import { Spin } from "antd";
import { LoadingOutlined } from "@ant-design/icons";

interface LoadingProps {
  size?: "small" | "default" | "large";
  tip?: string;
  fullscreen?: boolean;
}

const Loading: React.FC<LoadingProps> = ({
  size = "default",
  tip,
  fullscreen = false,
}) => {
  const content = (
    <Spin
      size={size}
      tip={tip}
      indicator={<LoadingOutlined spin />}
    />
  );

  if (fullscreen) {
    return (
      <div
        style={{
          position: "fixed",
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: "rgba(255, 255, 255, 0.9)",
          zIndex: 9999,
        }}
      >
        {content}
      </div>
    );
  }

  return content;
};

export default Loading;
