// 交互框架：靠近并看向可交互物时出现淡提示，按 E 执行。四种动作：拿起、阅读、放置、交给（本幕用前三种）。
// 类各自在同名文件里：Interactable.cs、Interactor.cs（Unity 要求 MonoBehaviour 与文件同名）。
namespace Lousu.Gameplay
{
    public enum InteractKind { Read, OpenMap, Token, Classic, Place, Give }
}
