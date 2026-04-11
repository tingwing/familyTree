import React, { useState } from "react";
import { Card, Timeline, Button, Space, Modal, Form, Select, DatePicker, Tag, message, Empty, Input, Popconfirm } from "antd";
import { PlusOutlined, ClockCircleOutlined, EditOutlined, DeleteOutlined, FileTextOutlined } from "@ant-design/icons";
import type { Dayjs } from "dayjs";
import dayjs from "dayjs";

interface FamilyHistoryProps {
  familyTreeId: string;
  events: any[];
  onAddEvent?: () => void;
}

const FamilyHistory: React.FC<FamilyHistoryProps> = ({ familyTreeId, events, onAddEvent }) => {
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();
  const [deleteEventId, setDeleteEventId] = useState<string | null>(null);

  const eventTypes = [
    { label: "里程碑", value: "milestone", color: "red" },
    { label: "家族事件", value: "event", color: "blue" },
    { label: "记忆", value: "memory", color: "green" },
    { label: "其他", value: "other", color: "orange" },
  ];

  const handleSubmit = async (values: any) => {
    try {
      await onAddEvent(values);
      form.resetFields();
      setModalOpen(false);
      message.success("历史事件添加成功");
    } catch (error) {
      console.error("Event creation error:", error);
    }
  };

  const handleDelete = (eventId: string) => {
    Modal.confirm({
      title: "确认删除",
      content: "确定要删除这条历史记录吗？删除后将无法恢复。",
      okText: "删除",
      cancelText: "取消",
      okType: "danger",
      onOk: async () => {
        try {
          // TODO: Call API to delete event
          message.success("历史记录删除成功");
          setDeleteEventId(null);
        } catch (error) {
          console.error("Event deletion error:", error);
        }
      },
    });
  };

  const getEventIcon = (eventType: string) => {
    return <ClockCircleOutlined />;
  };

  const getEventColor = (eventType: string) => {
    const type = eventTypes.find((t) => t.value === eventType);
    return type ? type.color : "blue";
  };

  const getEventLabel = (eventType: string) => {
    const type = eventTypes.find((t) => t.value === eventType);
    return type ? type.label : "其他";
  };

  return (
    <Card
      title={
        <Space>
          <span>家族历史</span>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
            添加事件
          </Button>
        </Space>
      }
    style={{ marginBottom: 20 }}
    >
      {events.length === 0 ? (
        <Empty
          image={Empty.PRESENTED_IMAGE_SIMPLE}
          description={
            <Space direction="vertical">
              <span>暂无历史记录</span>
              <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
                添加第一个事件
              </Button>
            </Space>
          }
        />
      ) : (
        <Timeline
          mode="left"
          items={events.map((event) => {
            return {
              color: getEventColor(event.event_type),
              dot: <span style={{ fontSize: 14 }}>.</span>,
              children: (
                <div>
                  <div
                    style={{
                      marginBottom: 8,
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "flex-start",
                    }}
                  >
                    <div>
                      <Space>
                        <Tag color={getEventColor(event.event_type)}>
                          {getEventLabel(event.event_type)}
                        </Tag>
                        <span style={{ marginLeft: 8, fontWeight: "bold" }}>
                          {event.title}
                        </span>
                      </Space>
                      <div style={{ fontSize: "12px", color: "#666", marginTop: 4 }}>
                        {event.description}
                      </div>
                    </div>

                    <div style={{ flexShrink: 0 }}>
                      <Space>
                        <Button type="link" size="small" icon={<FileTextOutlined />}>
                          编辑
                        </Button>
                        <Popconfirm
                          title="确定要删除这条历史记录吗？"
                          onConfirm={() => handleDelete(event.id)}
                          okText="删除"
                          okType="danger"
                          cancelText="取消"
                        >
                          <Button type="link" size="small" danger icon={<DeleteOutlined />}>
                            删除
                          </Button>
                        </Popconfirm>
                      </Space>
                      <div style={{ fontSize: "12px", color: "#999" }}>
                        {dayjs(event.event_date).format("YYYY-MM-DD HH:mm")}
                      </div>
                    </div>
                  </div>
                </div>
              ),
            };
          })}
        />
      )}

      <Modal
        open={modalOpen}
        title={
          <Space>
            <PlusOutlined />
            <span>添加历史事件</span>
          </Space>
        }
        onCancel={() => setModalOpen(false)}
        footer={[
          <Button key="back" icon={<ClockCircleOutlined />} onClick={() => setModalOpen(false)}>
            取消
          </Button>,
          <Button key="submit" type="primary" onClick={() => form.submit()} htmlType="submit">
            添加
          </Button>,
        ]}
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item
            label="事件标题"
            name="title"
            rules={[{ required: true, message: "请输入事件标题" }]}
          >
            <Input placeholder="请输入事件标题" />
          </Form.Item>

          <Form.Item
            label="事件类型"
            name="eventType"
            rules={[{ required: true, message: "请选择事件类型" }]}
          >
            <Select placeholder="请选择事件类型">
              {eventTypes.map((type) => (
                <Select.Option key={type.value} value={type.value}>
                  <span style={{ color: type.color }}>
                    {type.label}
                  </span>
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            label="事件日期"
            name="eventDate"
            rules={[{ required: true, message: "请选择事件日期" }]}
          >
            <DatePicker style={{ width: "100%" }} />
          </Form.Item>

          <Form.Item label="详细描述">
            <Input.TextArea
              name="description"
              placeholder="输入详细描述"
              rows={4}
              maxLength={1000}
            />
          </Form.Item>

          <Form.Item label="相关成员（可选）">
            <Select
              mode="multiple"
              placeholder="选择相关成员"
              maxTagCount={5}
            >
              {/* TODO: Populate with actual members */}
            </Select>
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  );
};

export default FamilyHistory;
