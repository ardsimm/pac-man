import sys
from typing import (
    Any,
    Callable,
    ClassVar,
    Dict,
    Generic,
    List,
    Optional,
    TypeVar,
    cast,
)

from pydantic import BaseModel, ValidationError

from src.store.store_exceptions import (
    StoreIntitializationError,
    StoreSerializationError,
    StoreUpdateError,
)

# Root
R = TypeVar("R", bound=BaseModel)
# Slice
S = TypeVar("S", bound=BaseModel)


class View(Generic[R, S]):

    _field_name: str
    _root: R
    _store: "Store[R]"
    _model: type[S]

    def __init__(
        self, field_name: str, root: R, store: "Store[R]", model: type[S]
    ) -> None:
        self._field_name = field_name
        self._root = root
        self._store = store
        self._model = model

    @property
    def model(self) -> type[S]:
        return self._model

    def get(self) -> S:
        return cast(S, getattr(self._root, self._field_name)).model_copy(
            deep=True
        )

    def get_fromroot(self, root: R) -> S:
        return cast(S, getattr(root, self._field_name)).model_copy(deep=True)

    def _update_root(self, new_root: R) -> None:
        self._root = new_root.model_copy(deep=True)

    def set(self, value: S) -> None:
        if not isinstance(value, self._model):
            raise StoreUpdateError(f"Error updating view for store {
                    self._store.__class__.__name__
                }: excpected value of type {
                    self._model.__name__
                }, got {
                    value.__class__.__name__
                }")
        self._store._model_copy(update={self._field_name: value})

    def subscribe(self, callback: Callable[[S], None]) -> Callable[[], None]:
        return self._store.subscribe(self, callback)


class Store(Generic[R]):

    _root: R
    _subs: Dict[View[R, Any], List[Callable[[Any], None]]]
    _root_subs: List[Callable[[R], None]]
    _save_file_path: Optional[str]
    _views: List[View[R, Any]]

    def __init__(
        self,
        model: type[R],
        initial: Optional[R] = None,
        save_file_path: Optional[str] = None,
    ) -> None:
        if initial is None:
            if save_file_path is None:
                raise StoreIntitializationError(
                    "Cannot initialized store with both"
                    + " None initial and save file"
                )
            try:
                with open(save_file_path) as save_file:
                    initial = model.model_validate_json(save_file.read())
            except OSError as e:
                raise StoreSerializationError(
                    f"Failed to load stored object: {e}"
                ) from e
            except ValidationError as e:
                raise StoreIntitializationError(
                    f"Failed to intialize {
                        model.__class__.__name__
                    } store: {e}"
                )
        self._root = initial
        self._subs = {}
        self._root_subs = []
        self._views = []
        self._save_file_path = save_file_path

    def get_view(self, field_name: str, model: type[S]) -> View[R, S]:
        slicing_views = [view for view in self._views if model == view.model]
        if len(slicing_views) > 0:
            return slicing_views[0]
        view = View[R, S](field_name, self._root, self, model)
        if not isinstance(getattr(self._root, field_name), model):
            raise TypeError(f"Invalid type {model} for field {field_name}")
        self._views.append(view)
        return view

    def get(self) -> R:
        return self._root.model_copy(deep=True)

    def select(self, view: View[R, S]) -> S:
        return view.get()

    def select_root(self) -> R:
        return self._root.model_copy(deep=True)

    def subscribe(
        self, view: View[R, S], callback: Callable[[S], None]
    ) -> Callable[[], None]:
        view_subscribers = self._subs.setdefault(view, [])
        view_subscribers.append(callback)

        def unsubscribe() -> None:
            view_subscribers.remove(callback)

        return unsubscribe

    def subscribe_root(
        self, callback: Callable[[R], None]
    ) -> Callable[[], None]:
        self._root_subs.append(callback)

        def unsubscribe() -> None:
            self._root_subs.remove(callback)

        return unsubscribe

    def replace(self, new_root: R) -> None:
        self._commit(new_root.model_copy(deep=True))

    def _model_copy(self, update: Dict[str, S]) -> None:
        self._commit(self._root.model_copy(update=update, deep=True))

    def _commit(self, new: R) -> None:
        old = self._root
        self._root = new.model_copy(deep=True)
        if old == new:
            return
        for view in self._views:
            callbacks = self._subs.get(view)
            if callbacks is not None:
                for callback in callbacks:
                    if view.get_fromroot(old) != view.get_fromroot(new):
                        callback(view.get_fromroot(new))
            view._update_root(new)
        for callback in self._root_subs:
            callback(new)
        if self._save_file_path is not None:
            try:
                self.save(new)
            except StoreSerializationError as e:
                print(e, file=sys.stderr)

    def save(self, value: Optional[R] = None) -> None:
        if self._save_file_path is None:
            raise StoreSerializationError(f"Failed to serialize {
                    self._root.__class__.__name__
                }: no save file registered for store")
        if value is None:
            value = self._root
        try:
            with open(self._save_file_path, "w") as save_file:
                save_file.write(value.model_dump_json())
        except OSError as e:
            raise StoreSerializationError(f"Error while serializing store {
                    value.__class__.__name__
                }: {e}")


class StoreFactory:

    _instances: ClassVar[Dict[type, Store[Any]]] = {}

    @classmethod
    def create_instance(
        cls,
        model: type[R],
        initial: Optional[R] = None,
        save_file_path: Optional[str] = None,
    ) -> Store[R]:
        known_instance = cls._instances.get(model)
        if known_instance is not None:
            raise StoreIntitializationError(
                f"Model {model.__name__} already has a Store instanciated"
            )
        store = Store(
            model=model, initial=initial, save_file_path=save_file_path
        )
        cls._instances[model] = store
        return store

    @classmethod
    def get_instance(cls, model: type[R]) -> Store[R]:
        store: Store[R] = cls._instances[model]
        return store
