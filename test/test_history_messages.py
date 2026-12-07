import pytest
import json
from ultimate.history_messages import add_message, get_history, get_recent_messages, clear_history, save_history, load_history
import ultimate.history_messages as history_mod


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





# ==========================================
# 1. 测试 save_history
# ==========================================
def test_save_history_success(tmp_path):
    """测试正常保存数据到文件"""
    # tmp_path 是 pytest 提供的临时目录（Path对象）
    test_file = tmp_path / "sub_dir" / "history.json"

    # 给全局变量塞点数据
    history_mod._history = [{"role": "user", "content": "你好"}]

    # 执行保存（注意：这里会自动测试 mkdir(parents=True) 的逻辑）
    save_history(test_file)

    # 断言 1：文件被创建了
    assert test_file.exists()

    # 断言 2：文件内容是否正确
    with open(test_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        assert data == [{"role": "user", "content": "你好"}]


# ==========================================
# 2. 测试 load_history
# ==========================================
def test_load_history_file_not_exist(tmp_path):
    """测试文件不存在时，"""
    missing_file = tmp_path / "not_exist.json"
    assert load_history(missing_file) == []




def test_load_history_success(tmp_path):
    """测试正常读取合法文件"""
    test_file = tmp_path / "valid.json"

    # 手动创建一个合法的 JSON 文件
    mock_data = [{"role": "system", "content": "初始化"}]
    with open(test_file, 'w', encoding='utf-8') as f:
        json.dump(mock_data, f)

    # 执行加载
    result = load_history(test_file)

    # 断言 1：返回值是否和我们预想的一样
    assert result == mock_data
    # 断言 2：全局变量 _history 是否被成功修改
    assert history_mod._history == mock_data


def test_load_history_invalid_json(tmp_path, capsys):
    """测试文件存在，但内容不是合法 JSON 的情况"""
    test_file = tmp_path / "corrupted.json"

    # 手动写入一段非法的 JSON 格式
    test_file.write_text("{ this is not valid json ", encoding='utf-8')

    # 执行加载
    with pytest.raises(json.decoder.JSONDecodeError):
        result = load_history(test_file)

    # 断言 1：是否将全局变量设置为兜底的空列表
    assert history_mod._history == []

