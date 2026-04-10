import React, { useEffect } from "react";
import ReactECharts, { EChartsReactCore, EChartsOption } from "echarts-for-react";

interface RadiationChartProps {
  data: any[];
  centerName?: string;
}

const RadiationChart: React.FC<RadiationChartProps> = ({ data, centerName }) => {
  const [chartOption, setChartOption] = React.useState<EChartsOption>({});

  useEffect(() => {
    if (data && data.length > 0) {
      const option: EChartsOption = {
        series: [
          {
            type: "sunburst",
            data: data,
            radius: [0, "95%"],
            itemStyle: {
              borderRadius: 7,
              borderWidth: 0,
            },
            label: {
              rotate: "radial",
              align: "center",
            },
            emphasis: {
              label: {
                show: true,
                fontSize: 16,
                fontWeight: "bold",
              },
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: "rgba(0, 0, 0, 0.5)",
              },
            },
          },
        ],
      };

      setChartOption(option);
    }
  }, [data]);

  return (
    <div style={{ width: "100%", height: "600px" }}>
      <ReactECharts
        option={chartOption}
        style={{ height: "100%" }}
      />
      <div style={{ textAlign: "center", marginTop: "20px" }}>
        {centerName && <h3>{centerName}</h3>}
      </div>
    </div>
  );
};

export default RadiationChart;
