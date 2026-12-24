import { useState } from "react";
import { Form, Input, Modal, Typography } from "antd";
import type { ApiClient, UserRecord } from "../api/client";
import type { TranslateFn } from "../types";

interface Props {
  api: ApiClient;
  user: UserRecord;
  tr: TranslateFn;
  onCancel: () => void;
  onSuccess: () => void;
}

export default function ResetPasswordDialog({ api, user, tr, onCancel, onSuccess }: Props) {
  const [form] = Form.useForm<{ password: string; confirm: string }>();
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  async function submit({ password }: { password: string }) {
    if (saving) return;
    setSaving(true);
    setError("");
    try {
      const result = await api.resetUserPassword(user.user_id, password);
      if (result.result_code !== 0) throw new Error();
      onSuccess();
    } catch {
      setError(tr("Reset failed. Check the account and try again.", "重置失败，请确认账号仍然存在后重试。"));
      setSaving(false);
    }
  }

  return (
    <Modal open width={440} title={tr("Reset password", "重置密码")}
      okText={tr("Confirm reset", "确认重置")} cancelText={tr("Cancel", "取消")}
      onOk={() => form.submit()} onCancel={onCancel} confirmLoading={saving}
      cancelButtonProps={{ disabled: saving }} closable={!saving} maskClosable={!saving} keyboard={!saving}>
      <Typography.Paragraph>
        <strong>{user.username || user.user_id}</strong>
        {user.username && user.username !== user.user_id && <Typography.Text type="secondary"> ({user.user_id})</Typography.Text>}
      </Typography.Paragraph>
      <Typography.Paragraph type="secondary">
        {tr("This user will need to sign in again. Their published chat links will expire.",
          "重置后，该用户需要重新登录，已发布的网页对话链接也将失效。")}
      </Typography.Paragraph>
      <Form form={form} disabled={saving} layout="vertical" onFinish={submit} requiredMark={false}>
        <Form.Item name="password" label={tr("New password", "新密码")} rules={[
          { required: true, whitespace: true, min: 8, max: 256, message: tr("Enter 8–256 characters.", "请输入 8 至 256 个字符。") },
        ]}>
          <Input.Password autoFocus autoComplete="new-password" placeholder={tr("8–256 characters", "8 至 256 个字符")} />
        </Form.Item>
        <Form.Item name="confirm" label={tr("Confirm password", "确认新密码")} dependencies={["password"]} rules={[
          { required: true, message: tr("Confirm the password.", "请再次输入新密码。") },
          ({ getFieldValue }) => ({
            validator(_, value) {
              return !value || getFieldValue("password") === value
                ? Promise.resolve()
                : Promise.reject(new Error(tr("Passwords do not match.", "两次输入的新密码不一致。")));
            },
          }),
        ]}>
          <Input.Password autoComplete="new-password" onPressEnter={() => form.submit()} />
        </Form.Item>
        {error && <div role="alert"><Typography.Text type="danger">{error}</Typography.Text></div>}
      </Form>
    </Modal>
  );
}
