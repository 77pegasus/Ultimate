import pytest
# 假设你的代码保存在 src/ultimate/chat.py 中
from ultimate.history_messages import add_message, get_history, get_recent_messages, clear_history


# --- 1. 核心机制：在每个测试用例运行前后自动清理环境 ---
@pytest.fixture(autouse=True)
def clean_history():
    """自动执行的夹具：每个测试开始前和结束后都清空历史记录"""
    clear_history()
    yield
    clear_history()


# --- 2. 测试 add_message 函数 ---
def test_add_message_success():
    """测试正常添加"""
    add_message("user", "Hello")
    add_message("assistant", "Hi there")

    history = get_history()
    assert len(history) == 2
    assert history[0] == {"role": "user", "content": "Hello"}
    assert history[1] == {"role": "assistant", "content": "Hi there"}


# 使用参数化测试各种非法的 content
@pytest.mark.parametrize("bad_content", [
    "",  # 空字符串
    "   ",  # 纯空格
    "\n\t",  # 换行和制表符
    123,  # 类型错误（整数）
    None,  # 类型错误（None）
    ["列表"],  # 类型错误（列表）
])
def test_add_message_invalid_content(bad_content):
    """测试不合法的 content"""
    with pytest.raises(ValueError, match="role or content invalid"):
        add_message("user", bad_content)


def test_add_message_invalid_role():
    """测试不合法的 role"""
    with pytest.raises(ValueError, match="role or content invalid"):
        add_message("admin", "Hello")  # admin 不在 _roles 中


# --- 3. 测试 get_history 函数 ---
def test_get_history_is_copy():
    """测试 get_history 返回的是副本（防止外部意外修改原列表）"""
    add_message("user", "Test")
    history1 = get_history()

    # 尝试修改返回的列表
    history1.append({"role": "system", "content": "Hacked"})

    # 原始历史不应受影响
    history2 = get_history()
    assert len(history2) == 1


# --- 4. 测试 get_recent_messages 函数 ---
def test_get_recent_messages_empty():
    """测试在没有历史记录时获取"""
    assert get_recent_messages(5) == []


def test_get_recent_messages_scenarios():
    """测试 n 的不同取值边界"""
    # 先准备3条数据
    add_message("user", "Msg 1")
    add_message("system", "Msg 2")
    add_message("assistant", "Msg 3")

    # 情况 A: n 大于总长度，返回全部
    assert len(get_recent_messages(10)) == 3

    # 情况 B: n 等于总长度，返回全部
    assert len(get_recent_messages(3)) == 3

    # 情况 C: n 在 0 到总长度之间，返回后 n 条
    recent_2 = get_recent_messages(2)
    assert len(recent_2) == 2
    assert recent_2[0]["content"] == "Msg 2"  # 倒数第2条
    assert recent_2[1]["content"] == "Msg 3"  # 倒数第1条

    # 情况 D: n = 0，返回空列表
    assert get_recent_messages(0) == []

    # 情况 E: n < 0，返回空列表
    assert get_recent_messages(-5) == []


# --- 5. 测试 clear_history 函数 ---
def test_clear_history():
    """测试清空历史记录"""
    add_message("user", "Hello")
    assert len(get_history()) == 1

    clear_history()

    assert len(get_history()) == 0